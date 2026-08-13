"""s10: Skills

Motto: Knowledge is written into the log on demand

Loading a SKILL.md does not mutate the system prompt string in place.
It appends a user/message with source=inject. The next step's
derive_messages() projection includes it. The loop is unchanged aside
from flushing the inject queue between steps.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from openai import OpenAI

REPO = Path(__file__).resolve().parent.parent


def _load_chapter(folder: str):
    if folder in sys.modules:
        return sys.modules[folder]
    path = REPO / folder / "code.py"
    spec = importlib.util.spec_from_file_location(folder, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[folder] = mod
    spec.loader.exec_module(mod)
    return mod


_s07 = _load_chapter("s07_waterfall")
_s09 = _load_chapter("s09_approval")
ROOT = _s07.ROOT
Context = _s07.Context
Event = _s07.Event
append = _s07.append
derive_messages = _s07.derive_messages
load_dotenv = _s07.load_dotenv
model_name = _s07.model_name
next_turn_number = _s07.next_turn_number
require_client = _s07.require_client
boot_approval = _s09.boot_approval

SKILLS_DIR = ROOT / "skills"


def list_skills() -> list[str]:
    if not SKILLS_DIR.exists():
        return []
    return sorted(p.parent.name for p in SKILLS_DIR.glob("*/SKILL.md"))


def read_skill(name: str) -> str:
    path = SKILLS_DIR / name / "SKILL.md"
    if not path.is_file():
        known = ", ".join(list_skills()) or "(none)"
        raise FileNotFoundError(f"unknown skill {name!r}. known: {known}")
    return path.read_text(encoding="utf-8")


def flush_injects(log: list[Event], ctx: Context, turn: int) -> None:
    pending: list[str] = getattr(ctx, "pending_injects", [])
    while pending:
        content = pending.pop(0)
        append(log, "user/message", content=content, source="inject", turn=turn)


def skills_plugin(ctx: Context) -> None:
    if not hasattr(ctx, "pending_injects"):
        ctx.pending_injects = []  # type: ignore[attr-defined]

    def load_skill(name: str) -> str:
        try:
            body = read_skill(name)
        except FileNotFoundError as exc:
            return str(exc)
        wrapped = f"[injected skill: {name}]\n{body}"
        ctx.pending_injects.append(wrapped)  # type: ignore[attr-defined]
        return f"queued inject for skill {name} ({len(body)} chars); it becomes a user/message before the next step"

    ctx.effect(
        ctx.tools.register(
            "load_skill",
            "Load a skill from skills/<name>/SKILL.md into the session log (source=inject).",
            {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
            load_skill,
        )
    )
    ctx.effect(
        ctx.prompt.register(
            "skills",
            lambda: (
                "Skills are files, not hidden prompt text. "
                f"Available: {', '.join(list_skills()) or '(none)'}. "
                "Call load_skill to inject one into the log."
            ),
        )
    )


def boot_skills(approval_mode: str = "ask") -> Context:
    ctx = boot_approval(approval_mode)
    ctx.plugin(skills_plugin)
    return ctx


def agent_loop(client: OpenAI, query: str, ctx: Context, log: list[Event] | None = None) -> str:
    """Same while as s07, plus flushing ctx.pending_injects before the next model call."""
    log = log if log is not None else []
    ctx.parent_log = log  # type: ignore[attr-defined]
    turn = next_turn_number(log)
    append(log, "turn/start", turn=turn)
    claimed = {"content": query, "reject": False}
    claimed = ctx.pre_step.run(claimed, lambda c: c)
    if claimed.get("reject"):
        append(log, "turn/end", turn=turn, reason="pre-step-reject")
        return "(turn rejected before any step)"
    append(log, "user/message", content=claimed["content"], source="human", turn=turn)
    step = 0
    while True:
        step += 1
        append(log, "step/start", turn=turn, step=step)
        flush_injects(log, ctx, turn)
        system = ctx.prompt.assemble(ctx.tools)
        messages = derive_messages(log, system)
        response = client.chat.completions.create(
            model=model_name(),
            messages=messages,
            tools=ctx.tools.openai_tools() or None,
            max_tokens=4096,
        )
        message = response.choices[0].message
        tool_calls = [tc.model_dump() for tc in message.tool_calls] if message.tool_calls else None
        append(log, "assistant/message", content=message.content or "", tool_calls=tool_calls, turn=turn, step=step)
        if not message.tool_calls:
            append(log, "step/end", turn=turn, step=step)
            append(log, "turn/end", turn=turn, reason="natural_stop")
            return message.content or ""
        for call in message.tool_calls:
            args = call.function.arguments
            payload = json.loads(args) if isinstance(args, str) else (args or {})
            print(f"  tool {call.function.name}: {payload}")
            append(log, "tool/call", tool_call_id=call.id, name=call.function.name, arguments=payload, turn=turn, step=step)
            output = ctx.tools.execute(call.function.name, payload)
            append(log, "tool/result", tool_call_id=call.id, name=call.function.name, content=output, turn=turn, step=step)
        append(log, "step/end", turn=turn, step=step)


def main() -> None:
    client = require_client()
    ctx = boot_skills("ask")
    log: list[Event] = []
    print(f"s10 skills  available={list_skills()}")
    print("The model can call load_skill. Or type /skill demo-skill to inject now.")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        if query.startswith("/skill "):
            name = query.split(None, 1)[1]
            try:
                body = read_skill(name)
            except FileNotFoundError as exc:
                print(f"  {exc}")
                continue
            ctx.pending_injects.append(f"[injected skill: {name}]\n{body}")  # type: ignore[attr-defined]
            print(f"  queued inject {name}; send a user message to open a turn")
            continue
        answer = agent_loop(client, query, ctx, log)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    load_dotenv()
    main()

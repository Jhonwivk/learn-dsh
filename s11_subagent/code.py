"""s11: Subagent

Motto: A child agent gets its own log; scope is not inherited

Parent and child share tools by booting the same plugins. They do not
share a session log. The only connection is lineage events on the parent
log (subagent/start, subagent/end). The loop is the s10 loop, reused.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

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
_s08 = _load_chapter("s08_capability_seam")
_s09 = _load_chapter("s09_approval")
_s10 = _load_chapter("s10_skills")
Context = _s07.Context
Event = _s07.Event
append = _s07.append
derive_messages = _s07.derive_messages
require_client = _s07.require_client
agent_loop = _s10.agent_loop
boot_skills = _s10.boot_skills
skills_plugin = _s10.skills_plugin
boot_seam = _s08.boot_seam
approval_plugin = _s09.approval_plugin
fail_closed_plugin = _s09.fail_closed_plugin


def child_messages_exclude_parent(parent_log: list[Event], child_log: list[Event], system: str) -> None:
    """Invariant helper: the child's projection must not contain the parent's human turns."""
    parent_human = [e["content"] for e in parent_log if e.get("kind") == "user/message" and e.get("source") == "human"]
    child_text = "\n".join(m.get("content") or "" for m in derive_messages(child_log, system) if m["role"] != "system")
    for snippet in parent_human:
        if snippet and snippet in child_text:
            raise AssertionError("child log inherited parent human text")


def record_lineage_start(parent_log: list[Event], child_id: str, task: str) -> Event:
    return append(parent_log, "subagent/start", child_id=child_id, task=task)


def record_lineage_end(parent_log: list[Event], child_id: str, summary: str, child_events: int) -> Event:
    return append(
        parent_log,
        "subagent/end",
        child_id=child_id,
        summary=summary,
        child_events=child_events,
    )


def boot_child() -> Context:
    """Same capability surface, empty session, no spawn_subagent (no nested fan-out in the lesson)."""
    ctx = boot_seam("sandbox", "workspace-write")
    ctx.plugin(fail_closed_plugin)
    ctx.plugin(approval_plugin("allow"))
    ctx.plugin(skills_plugin)
    return ctx


def subagent_plugin(ctx: Context) -> None:
    def spawn_subagent(task: str) -> str:
        client = getattr(ctx, "client", None)
        parent_log = getattr(ctx, "parent_log", None)
        if client is None or parent_log is None:
            return "error: spawn_subagent requires ctx.client and ctx.parent_log"
        child_id = f"sub-{sum(1 for e in parent_log if e.get('kind') == 'subagent/start') + 1}"
        record_lineage_start(parent_log, child_id, task)
        child_log: list[Event] = []
        child_ctx = boot_child()
        child_ctx.client = client  # type: ignore[attr-defined]
        print(f"  subagent {child_id} starting (new log, {len(parent_log)} parent events stay behind)")
        summary = agent_loop(client, task, child_ctx, child_log)
        if child_log is parent_log:
            raise RuntimeError("child must not reuse the parent session log")
        record_lineage_end(parent_log, child_id, summary, len(child_log))
        return f"[subagent {child_id} finished, {len(child_log)} child events]\n{summary}"

    ctx.effect(
        ctx.tools.register(
            "spawn_subagent",
            "Run a child agent with a fresh session log. Pass a self-contained task. "
            "The child does not see this conversation.",
            {"type": "object", "properties": {"task": {"type": "string"}}, "required": ["task"]},
            spawn_subagent,
        )
    )
    ctx.effect(
        ctx.prompt.register(
            "subagent",
            lambda: (
                "You may call spawn_subagent for an isolated subtask. "
                "The child gets its own log; it will not see prior turns. "
                "Summaries come back as the tool result. Do not assume it inherited your files list."
            ),
        )
    )


def boot_subagent(approval_mode: str = "ask") -> Context:
    ctx = boot_skills(approval_mode)
    ctx.plugin(subagent_plugin)
    return ctx


def main() -> None:
    client = require_client()
    ctx = boot_subagent("ask")
    ctx.client = client  # type: ignore[attr-defined]
    log: list[Event] = []
    print("s11 subagent  child sessions get a new log; lineage is data, not shared history")
    print("Ask the parent to delegate, or type /spawn <task>")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        if query.startswith("/spawn "):
            task = query.split(None, 1)[1]
            ctx.parent_log = log  # type: ignore[attr-defined]
            print(ctx.tools.execute("spawn_subagent", {"task": task}))
            continue
        answer = agent_loop(client, query, ctx, log)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    main()

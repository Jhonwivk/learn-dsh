"""s07: Waterfall

Motto: Listeners must call next()

Tool execution is pre_execute -> execute -> post_execute.
agent/pre-step runs before the model call. Returning without next()
short-circuits: reject the step or deny the tool. The while loop is unchanged.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = ROOT / "workspace"
WORKSPACE.mkdir(exist_ok=True)

Event = dict[str, Any]
Handler = Callable[..., str]
Dispose = Callable[[], None]


def load_dotenv() -> None:
    path = ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def require_client() -> OpenAI:
    load_dotenv()
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key or key.startswith("sk-..."):
        print("Set DEEPSEEK_API_KEY in .env (copy .env.example).")
        sys.exit(1)
    return OpenAI(
        api_key=key,
        base_url=os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
    )


def model_name() -> str:
    return os.environ.get("DSH_MODEL", "deepseek-v4-flash")


def safe_path(rel: str) -> Path:
    target = (WORKSPACE / rel).resolve()
    workspace = WORKSPACE.resolve()
    if target != workspace and workspace not in target.parents:
        raise PermissionError(f"path escapes workspace: {rel}")
    return target


def run_bash(command: str) -> str:
    result = subprocess.run(
        command, shell=True, cwd=WORKSPACE, capture_output=True, text=True, timeout=30
    )
    text = (result.stdout or "") + (result.stderr or "")
    if result.returncode != 0:
        text = f"exit {result.returncode}\n{text}"
    return text[-8000:] or "(no output)"


def run_read(path: str, limit: int | None = None) -> str:
    text = safe_path(path).read_text(encoding="utf-8")
    if limit is not None:
        text = "\n".join(text.splitlines()[: int(limit)])
    return text[-16000:] or "(empty)"


def run_write(path: str, content: str) -> str:
    dest = safe_path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")
    return f"wrote {path} ({len(content)} chars)"


def run_edit(path: str, old_text: str, new_text: str) -> str:
    dest = safe_path(path)
    original = dest.read_text(encoding="utf-8")
    if old_text not in original:
        return "error: old_text not found"
    dest.write_text(original.replace(old_text, new_text, 1), encoding="utf-8")
    return f"edited {path}"


class Waterfall:
    """Around-middleware. A listener receives (value, next). Skip next() to short-circuit."""

    def __init__(self) -> None:
        self.listeners: list[Callable] = []

    def use(self, fn: Callable) -> Dispose:
        self.listeners.append(fn)

        def dispose() -> None:
            if fn in self.listeners:
                self.listeners.remove(fn)

        return dispose

    def run(self, value: Any, terminal: Callable[[Any], Any] | None = None) -> Any:
        listeners = list(self.listeners)

        def dispatch(i: int, current: Any) -> Any:
            if i >= len(listeners):
                return terminal(current) if terminal else current

            def next_fn(updated: Any = None) -> Any:
                nxt = current if updated is None else updated
                return dispatch(i + 1, nxt)

            return listeners[i](current, next_fn)

        return dispatch(0, value)


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, dict[str, Any]] = {}
        self.pre_execute = Waterfall()
        self.post_execute = Waterfall()

    def register(self, name: str, description: str, parameters: dict, handler: Handler) -> Dispose:
        self._tools[name] = {
            "schema": {
                "type": "function",
                "function": {"name": name, "description": description, "parameters": parameters},
            },
            "handler": handler,
        }

        def dispose() -> None:
            self._tools.pop(name, None)

        return dispose

    def openai_tools(self) -> list[dict[str, Any]]:
        return [t["schema"] for t in self._tools.values()]

    def names(self) -> list[str]:
        return list(self._tools)

    def execute(self, name: str, arguments: dict[str, Any]) -> str:
        call = {"name": name, "arguments": arguments, "denied": None}

        def terminal(current: dict) -> str:
            if current.get("denied"):
                return str(current["denied"])
            tool = self._tools.get(current["name"])
            if tool is None:
                return f"Unknown tool: {current['name']}"
            result = tool["handler"](**current["arguments"])
            return self.post_execute.run({"call": current, "result": result}, lambda c: c["result"])

        result = self.pre_execute.run(call, terminal)
        if isinstance(result, dict):
            return str(result.get("denied") or "denied")
        return str(result)


class SystemPrompt:
    def __init__(self) -> None:
        self._sections: list[tuple[str, Callable[[], str]]] = []

    def register(self, name: str, render: Callable[[], str]) -> Dispose:
        entry = (name, render)
        self._sections.append(entry)

        def dispose() -> None:
            self._sections[:] = [s for s in self._sections if s is not entry]

        return dispose

    def assemble(self, tools: ToolRegistry) -> str:
        parts = [render() for _, render in self._sections if render()]
        parts.append("Available tools: " + (", ".join(tools.names()) or "(none)"))
        return "\n\n".join(parts)


class Context:
    def __init__(self) -> None:
        self.tools = ToolRegistry()
        self.prompt = SystemPrompt()
        self.pre_step = Waterfall()
        self._disposers: list[Dispose] = []

    def effect(self, dispose: Dispose) -> Dispose:
        self._disposers.append(dispose)
        return dispose

    def plugin(self, apply: Callable[["Context"], None]) -> None:
        apply(self)

    def dispose(self) -> None:
        while self._disposers:
            self._disposers.pop()()


def persona_plugin(ctx: Context) -> None:
    ctx.effect(ctx.prompt.register("persona", lambda: "You are a coding agent powered by a DeepSeek model."))
    ctx.effect(ctx.prompt.register("cwd", lambda: f"Your working directory is {WORKSPACE}."))


def bash_plugin(ctx: Context) -> None:
    ctx.effect(
        ctx.tools.register(
            "bash",
            "Run a shell command inside the workspace.",
            {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
            lambda command: run_bash(command),
        )
    )


def fs_plugin(ctx: Context) -> None:
    ctx.effect(
        ctx.tools.register(
            "read_file",
            "Read a workspace file.",
            {"type": "object", "properties": {"path": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["path"]},
            lambda path, limit=None: run_read(path, limit),
        )
    )
    ctx.effect(
        ctx.tools.register(
            "write_file",
            "Write a workspace file.",
            {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]},
            lambda path, content: run_write(path, content),
        )
    )
    ctx.effect(
        ctx.tools.register(
            "edit_file",
            "Replace the first occurrence of old_text.",
            {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "old_text": {"type": "string"},
                    "new_text": {"type": "string"},
                },
                "required": ["path", "old_text", "new_text"],
            },
            lambda path, old_text, new_text: run_edit(path, old_text, new_text),
        )
    )


def deny_rm_plugin(ctx: Context) -> None:
    """Example policy: deny bash that contains rm -rf, without touching the loop."""

    def gate(call: dict, next_fn: Callable) -> Any:
        if call["name"] == "bash" and "rm -rf" in call["arguments"].get("command", ""):
            call["denied"] = "denied by policy: rm -rf is blocked"
            return call  # no next() → short-circuit
        return next_fn(call)

    ctx.effect(ctx.tools.pre_execute.use(gate))


def boot(*plugins: Callable[[Context], None]) -> Context:
    ctx = Context()
    for plugin in plugins:
        ctx.plugin(plugin)
    return ctx


def append(log: list[Event], kind: str, **payload: Any) -> Event:
    event = {"seq": len(log), "kind": kind, **payload}
    log.append(event)
    return event


def derive_messages(log: list[Event], system: str) -> list[dict[str, Any]]:
    messages: list[dict[str, Any]] = [{"role": "system", "content": system}]
    for event in log:
        kind = event["kind"]
        if kind == "user/message":
            messages.append({"role": "user", "content": event["content"]})
        elif kind == "assistant/message":
            messages.append(
                {
                    "role": "assistant",
                    "content": event.get("content") or "",
                    "tool_calls": event.get("tool_calls") or None,
                }
            )
        elif kind == "tool/result":
            messages.append(
                {"role": "tool", "tool_call_id": event["tool_call_id"], "content": event["content"]}
            )
    return messages


def next_turn_number(log: list[Event]) -> int:
    turns = [e["turn"] for e in log if e["kind"] == "turn/start"]
    return (max(turns) + 1) if turns else 1


def agent_loop(client: OpenAI, query: str, ctx: Context, log: list[Event] | None = None) -> str:
    log = log if log is not None else []
    turn = next_turn_number(log)
    append(log, "turn/start", turn=turn)
    claimed = {"content": query, "reject": False}

    def enter(current: dict, next_fn: Callable) -> dict:
        return next_fn(current)

    claimed = ctx.pre_step.run(claimed, lambda c: c)
    if claimed.get("reject"):
        append(log, "turn/end", turn=turn, reason="pre-step-reject")
        return "(turn rejected before any step)"
    append(log, "user/message", content=claimed["content"], source="human", turn=turn)
    step = 0
    while True:
        step += 1
        append(log, "step/start", turn=turn, step=step)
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
    ctx = boot(persona_plugin, bash_plugin, fs_plugin, deny_rm_plugin)
    log: list[Event] = []
    print(f"s07 waterfall  tools={ctx.tools.names()}")
    print("Policy: bash containing 'rm -rf' is denied without changing the loop.")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        answer = agent_loop(client, query, ctx, log)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    main()

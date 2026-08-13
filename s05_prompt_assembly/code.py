"""s05: Prompt Assembly

Motto: Reassemble the prefix every step

System prompt is not a frozen string. Each step collects registered sections
plus the live tool schemas. The loop still does not special-case any section.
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


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, dict[str, Any]] = {}

    def register(self, name: str, description: str, parameters: dict, handler: Handler):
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
        tool = self._tools.get(name)
        if tool is None:
            return f"Unknown tool: {name}"
        return tool["handler"](**arguments)


class SystemPrompt:
    def __init__(self) -> None:
        self._sections: list[tuple[str, Callable[[], str]]] = []

    def register(self, name: str, render: Callable[[], str]):
        self._sections.append((name, render))

        def dispose() -> None:
            self._sections[:] = [(n, r) for n, r in self._sections if n != name]

        return dispose

    def assemble(self, tools: ToolRegistry) -> str:
        parts = [render() for _, render in self._sections if render()]
        names = ", ".join(tools.names()) or "(none)"
        parts.append(f"Available tools: {names}")
        return "\n\n".join(parts)


def default_registry() -> ToolRegistry:
    tools = ToolRegistry()
    tools.register(
        "bash",
        "Run a shell command inside the workspace.",
        {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
        lambda command: run_bash(command),
    )
    tools.register(
        "read_file",
        "Read a workspace file.",
        {"type": "object", "properties": {"path": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["path"]},
        lambda path, limit=None: run_read(path, limit),
    )
    tools.register(
        "write_file",
        "Write a workspace file.",
        {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]},
        lambda path, content: run_write(path, content),
    )
    tools.register(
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
    return tools


def default_prompt() -> SystemPrompt:
    prompt = SystemPrompt()
    prompt.register("persona", lambda: "You are a coding agent powered by a DeepSeek model.")
    prompt.register("cwd", lambda: f"Your working directory is {WORKSPACE}. Use relative paths.")
    prompt.register(
        "style",
        lambda: "Prefer dedicated file tools over bash for reads and edits. Be concise.",
    )
    return prompt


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


def agent_loop(
    client: OpenAI,
    query: str,
    log: list[Event] | None = None,
    tools: ToolRegistry | None = None,
    prompt: SystemPrompt | None = None,
) -> str:
    log = log if log is not None else []
    tools = tools or default_registry()
    prompt = prompt or default_prompt()
    turn = next_turn_number(log)
    append(log, "turn/start", turn=turn)
    append(log, "user/message", content=query, source="human", turn=turn)
    step = 0
    while True:
        step += 1
        append(log, "step/start", turn=turn, step=step)
        system = prompt.assemble(tools)
        messages = derive_messages(log, system)
        response = client.chat.completions.create(
            model=model_name(),
            messages=messages,
            tools=tools.openai_tools(),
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
            output = tools.execute(call.function.name, payload)
            append(log, "tool/result", tool_call_id=call.id, name=call.function.name, content=output, turn=turn, step=step)
        append(log, "step/end", turn=turn, step=step)


def main() -> None:
    client = require_client()
    tools = default_registry()
    prompt = default_prompt()
    log: list[Event] = []
    print(f"s05 prompt assembly  workspace={WORKSPACE}")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        answer = agent_loop(client, query, log, tools, prompt)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    main()

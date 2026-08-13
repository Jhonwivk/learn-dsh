"""s02: Session Log

Motto: Model-visible means logged

The loop is unchanged. The source of truth is no longer a messages list.
An append-only SessionEvent log is the only store; derive_messages()
projects what the model sees. Anything that reaches a model request must
be reconstructable from the log.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = ROOT / "workspace"
WORKSPACE.mkdir(exist_ok=True)

BASH_TOOL = {
    "type": "function",
    "function": {
        "name": "bash",
        "description": "Run a shell command inside the workspace directory.",
        "parameters": {
            "type": "object",
            "properties": {"command": {"type": "string"}},
            "required": ["command"],
        },
    },
}

SYSTEM = (
    "You are a coding agent. Your cwd is the workspace directory. "
    "Solve the user's task using the bash tool. Be concise."
)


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


def run_bash(command: str) -> str:
    result = subprocess.run(
        command,
        shell=True,
        cwd=WORKSPACE,
        capture_output=True,
        text=True,
        timeout=30,
    )
    text = (result.stdout or "") + (result.stderr or "")
    if result.returncode != 0:
        text = f"exit {result.returncode}\n{text}"
    return text[-8000:] or "(no output)"


# --- session log -------------------------------------------------------------

Event = dict[str, Any]


def append(log: list[Event], kind: str, **payload: Any) -> Event:
    event = {"seq": len(log), "kind": kind, **payload}
    log.append(event)
    return event


def derive_messages(log: list[Event], system: str = SYSTEM) -> list[dict[str, Any]]:
    """Project OpenAI chat messages from the append-only log. Never store a second copy."""
    messages: list[dict[str, Any]] = [{"role": "system", "content": system}]
    pending_assistant: dict[str, Any] | None = None
    for event in log:
        kind = event["kind"]
        if kind == "user/message":
            messages.append({"role": "user", "content": event["content"]})
        elif kind == "assistant/message":
            pending_assistant = {
                "role": "assistant",
                "content": event.get("content") or "",
                "tool_calls": event.get("tool_calls") or None,
            }
            messages.append(pending_assistant)
        elif kind == "tool/result":
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": event["tool_call_id"],
                    "content": event["content"],
                }
            )
    return messages


def assert_model_visible_is_logged(log: list[Event], messages: list[dict[str, Any]]) -> None:
    """Runtime invariant: every non-system message sent to the model comes from the log."""
    projected = derive_messages(log)
    # Compare roles and reconstructible content, ignore the system prompt object identity.
    def strip(ms: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out = []
        for m in ms:
            if m.get("role") == "system":
                continue
            item = {"role": m["role"], "content": m.get("content") or ""}
            if m.get("tool_calls"):
                item["tool_calls"] = m["tool_calls"]
            if m.get("tool_call_id"):
                item["tool_call_id"] = m["tool_call_id"]
            out.append(item)
        return out

    if strip(projected) != strip(messages):
        raise AssertionError("model-visible messages are not reconstructable from the session log")


def agent_loop(client: OpenAI, query: str, log: list[Event] | None = None) -> str:
    log = log if log is not None else []
    append(log, "user/message", content=query, source="human")
    while True:
        messages = derive_messages(log)
        assert_model_visible_is_logged(log, messages)
        response = client.chat.completions.create(
            model=model_name(),
            messages=messages,
            tools=[BASH_TOOL],
            max_tokens=4096,
        )
        message = response.choices[0].message
        tool_calls = None
        if message.tool_calls:
            tool_calls = [tc.model_dump() for tc in message.tool_calls]
        append(
            log,
            "assistant/message",
            content=message.content or "",
            tool_calls=tool_calls,
        )
        if not message.tool_calls:
            return message.content or ""
        for call in message.tool_calls:
            args = call.function.arguments
            payload = json.loads(args) if isinstance(args, str) else args
            command = payload.get("command", "")
            print(f"  tool bash: {command}")
            append(log, "tool/call", tool_call_id=call.id, name="bash", arguments=payload)
            output = run_bash(command)
            append(log, "tool/result", tool_call_id=call.id, name="bash", content=output)


def main() -> None:
    client = require_client()
    log: list[Event] = []
    print(f"s02 session log  workspace={WORKSPACE}")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        answer = agent_loop(client, query, log)
        print(f"agent> {answer}")
        print(f"  log events: {len(log)}\n")


if __name__ == "__main__":
    main()

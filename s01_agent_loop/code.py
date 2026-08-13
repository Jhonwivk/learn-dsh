"""s01: The Agent Loop

Motto: One loop and Bash is all you need

This lesson does not change a loop — it introduces the only loop.
One tool (bash) + while tool_calls remain = an agent.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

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
        print("Get a key at https://platform.deepseek.com")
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


def agent_loop(client: OpenAI, query: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": query},
    ]
    while True:
        response = client.chat.completions.create(
            model=model_name(),
            messages=messages,
            tools=[BASH_TOOL],
            max_tokens=4096,
        )
        message = response.choices[0].message
        messages.append(
            {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    tc.model_dump() for tc in (message.tool_calls or [])
                ]
                or None,
            }
        )
        if not message.tool_calls:
            return message.content or ""
        for call in message.tool_calls:
            args = call.function.arguments
            import json

            payload = json.loads(args) if isinstance(args, str) else args
            print(f"  tool bash: {payload.get('command')}")
            output = run_bash(payload.get("command", ""))
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": output,
                }
            )


def main() -> None:
    client = require_client()
    print(f"s01 agent loop  workspace={WORKSPACE}")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        answer = agent_loop(client, query)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    main()

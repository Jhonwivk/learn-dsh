"""s08: Capability Seam

Motto: A seam is three roles; swap the provider, move the world

Shell is a Service Definition (ctx.shell). LocalShell and SandboxShell are
providers. tool_bash is the consumer — it never imports a concrete runner.
The loop is unchanged.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from typing import Callable, Protocol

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
Context = _s07.Context
WORKSPACE = _s07.WORKSPACE
agent_loop = _s07.agent_loop
fs_plugin = _s07.fs_plugin
load_dotenv = _s07.load_dotenv
persona_plugin = _s07.persona_plugin
require_client = _s07.require_client
run_bash = _s07.run_bash

# Re-export for tests
__all__ = ["SandboxShell", "LocalShell", "boot_seam", "tool_bash_plugin", "Context"]

WRITE_HINT = re.compile(r"(^|\s)(rm|mv|cp|dd|chmod|mkdir|touch)\b|[>]{1,2}|tee\b")


class Shell(Protocol):
    def run(self, command: str) -> str: ...


class LocalShell:
    """Provider: cwd is workspace, but absolute paths are not fenced."""

    def run(self, command: str) -> str:
        return run_bash(command)


class SandboxShell:
    """Provider: file-effect policy. Not bwrap — the teaching version of ctx.sandbox."""

    def __init__(self, mode: str = "workspace-write") -> None:
        if mode not in {"read-only", "workspace-write", "danger-full-access"}:
            raise ValueError(mode)
        self.mode = mode

    def run(self, command: str) -> str:
        if self.mode == "danger-full-access":
            return run_bash(command)
        workspace = str(WORKSPACE.resolve())
        for token in command.split():
            cleaned = token.strip("'\"")
            if cleaned.startswith("/") and not cleaned.startswith(workspace):
                return f"denied by sandbox: path outside workspace: {cleaned}"
        if self.mode == "read-only" and WRITE_HINT.search(command):
            return "denied by sandbox: read-only"
        return run_bash(command)


def local_shell_plugin(ctx: Context) -> None:
    ctx.shell = LocalShell()  # type: ignore[attr-defined]


def sandbox_shell_plugin(mode: str = "workspace-write") -> Callable[[Context], None]:
    def apply(ctx: Context) -> None:
        ctx.shell = SandboxShell(mode)  # type: ignore[attr-defined]

    return apply


def tool_bash_plugin(ctx: Context) -> None:
    def handler(command: str) -> str:
        return ctx.shell.run(command)  # type: ignore[attr-defined]

    ctx.effect(
        ctx.tools.register(
            "bash",
            "Run a shell command. Execution world comes from ctx.shell, not from this tool.",
            {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
            handler,
        )
    )


def boot_seam(provider: str = "sandbox", mode: str = "workspace-write") -> Context:
    ctx = Context()
    ctx.plugin(persona_plugin)
    if provider == "local":
        ctx.plugin(local_shell_plugin)
    else:
        ctx.plugin(sandbox_shell_plugin(mode))
    ctx.plugin(tool_bash_plugin)
    ctx.plugin(fs_plugin)
    return ctx


def main() -> None:
    client = require_client()
    provider = "sandbox"
    ctx = boot_seam(provider)
    log: list = []
    print(f"s08 capability seam  provider={provider}  shell={type(ctx.shell).__name__}")
    print("Commands: /local  /sandbox  /readonly")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        if query == "/local":
            ctx.dispose()
            ctx = boot_seam("local")
            print(f"  shell={type(ctx.shell).__name__}")
            continue
        if query == "/sandbox":
            ctx.dispose()
            ctx = boot_seam("sandbox", "workspace-write")
            print(f"  shell={type(ctx.shell).__name__} mode=workspace-write")
            continue
        if query == "/readonly":
            ctx.dispose()
            ctx = boot_seam("sandbox", "read-only")
            print(f"  shell={type(ctx.shell).__name__} mode=read-only")
            continue
        answer = agent_loop(client, query, ctx, log)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    main()

"""s09: Approval

Motto: Approval is an event, not an if in the loop

Mutating tools fail closed: if no approval provider is mounted, writes are
denied. A provider may ask the human or auto-allow. The loop never branches
on permission.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any, Callable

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
load_dotenv = _s07.load_dotenv
require_client = _s07.require_client
WRITE_HINT = _s08.WRITE_HINT
boot_seam = _s08.boot_seam

MUTATING = {"write_file", "edit_file"}


def is_mutating(call: dict) -> bool:
    if call["name"] in MUTATING:
        return True
    if call["name"] == "bash":
        return bool(WRITE_HINT.search(call["arguments"].get("command", "")))
    return False


def fail_closed_plugin(ctx) -> None:
    def gate(call: dict, next_fn: Callable) -> Any:
        if is_mutating(call) and not getattr(ctx, "approval_present", False):
            call["denied"] = "denied: no approval provider"
            return call
        return next_fn(call)

    ctx.effect(ctx.tools.pre_execute.use(gate))


def approval_plugin(mode: str = "ask") -> Callable:
    """mode: ask | allow. Presence of this plugin sets approval_present."""

    def apply(ctx) -> None:
        ctx.approval_present = True

        def gate(call: dict, next_fn: Callable) -> Any:
            if not is_mutating(call):
                return next_fn(call)
            if mode == "allow":
                return next_fn(call)
            prompt = f"approve {call['name']} {call['arguments']}? [y/N] "
            try:
                ans = input(prompt).strip().lower()
            except EOFError:
                ans = "n"
            if ans != "y":
                call["denied"] = "denied by user"
                return call
            return next_fn(call)

        ctx.effect(ctx.tools.pre_execute.use(gate))

    return apply


def boot_approval(mode: str = "ask"):
    ctx = boot_seam("sandbox", "workspace-write")
    ctx.plugin(fail_closed_plugin)
    if mode != "absent":
        ctx.plugin(approval_plugin(mode if mode in {"ask", "allow"} else "ask"))
    return ctx


def main() -> None:
    agent_loop = _s07.agent_loop

    client = require_client()
    mode = "ask"
    ctx = boot_approval(mode)
    log: list = []
    print(f"s09 approval  mode={mode} (fail-closed if /absent)")
    print("Commands: /ask  /allow  /absent")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        if query in {"/ask", "/allow", "/absent"}:
            mode = query[1:]
            ctx.dispose()
            ctx = boot_approval(mode)
            print(f"  approval mode={mode} present={getattr(ctx, 'approval_present', False)}")
            continue
        answer = agent_loop(client, query, ctx, log)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    main()

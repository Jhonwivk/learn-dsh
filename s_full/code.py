"""s_full: capstone

Combines s01–s12. Optional --ptc registers run_code, which drives the
same tool execute pipeline from a small Python program (teaching Code Mode).
"""

from __future__ import annotations

import argparse
import importlib.util
import io
import sys
from pathlib import Path
from typing import Any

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
_s10 = _load_chapter("s10_skills")
_s12 = _load_chapter("s12_preset")
Context = _s07.Context
Event = _s07.Event
require_client = _s07.require_client
agent_loop = _s10.agent_loop
boot_preset = _s12.boot_preset

def ptc_plugin(ctx: Context) -> None:
    def _call(name: str, **kwargs: Any) -> str:
        return ctx.tools.execute(name, kwargs)

    def run_code(code: str) -> str:
        buf = io.StringIO()

        def _print(*args: Any, **kwargs: Any) -> None:
            kwargs.setdefault("file", buf)
            print(*args, **kwargs)

        ns: dict[str, Any] = {
            "bash": lambda command: _call("bash", command=command),
            "read_file": lambda path, limit=None: _call(
                "read_file", path=path, **({} if limit is None else {"limit": limit})
            ),
            "write_file": lambda path, content: _call("write_file", path=path, content=content),
            "edit_file": lambda path, old_text, new_text: _call(
                "edit_file", path=path, old_text=old_text, new_text=new_text
            ),
            "load_skill": lambda name: _call("load_skill", name=name),
        }
        safe_builtins = {
            "print": _print,
            "len": len,
            "str": str,
            "int": int,
            "range": range,
            "list": list,
            "dict": dict,
            "enumerate": enumerate,
            "min": min,
            "max": max,
            "True": True,
            "False": False,
            "None": None,
        }
        try:
            exec(code, {"__builtins__": safe_builtins}, ns)  # noqa: S102 — teaching sandbox
        except Exception as exc:  # noqa: BLE001 — surface the error to the model
            return f"run_code error: {type(exc).__name__}: {exc}\n{buf.getvalue()}"
        text = buf.getvalue().strip()
        return text or "(run_code finished with no print output)"

    ctx.effect(
        ctx.tools.register(
            "run_code",
            "Code Mode: run a short Python program. Helpers bash/read_file/write_file/"
            "edit_file/load_skill call the same execute pipeline (approval, sandbox, deny_rm).",
            {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]},
            run_code,
        )
    )
    ctx.effect(
        ctx.prompt.register(
            "ptc",
            lambda: (
                "Code Mode is on. Prefer run_code when several tool calls are one program. "
                "Helpers: bash(command), read_file(path), write_file(path, content), "
                "edit_file(path, old_text, new_text), load_skill(name). "
                "They are not a second loop — they call ctx.tools.execute."
            ),
        )
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="learn-dsh capstone agent")
    parser.add_argument("--preset", default="standard", help="presets/<name>.yaml")
    parser.add_argument("--ptc", action="store_true", help="register run_code (Code Mode)")
    parser.add_argument(
        "--approval",
        default=None,
        choices=["ask", "allow", "absent"],
        help="override yaml approval",
    )
    args = parser.parse_args(argv)

    client = require_client()
    ctx = boot_preset(args.preset, approval_mode=args.approval)
    if args.ptc:
        ctx.plugin(ptc_plugin)
    ctx.client = client  # type: ignore[attr-defined]
    log: list[Event] = []
    print(
        f"s_full  preset={getattr(ctx, 'preset_name', args.preset)}  "
        f"ptc={args.ptc}  tools={ctx.tools.names()}"
    )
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

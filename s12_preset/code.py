"""s12: Preset

Motto: A preset is a yaml file, not a new loop

The same agent_loop boots different plugin lists. minimal.yaml is bash
in a sandbox. standard.yaml adds fs, approval, skills, and subagent.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any, Callable

import yaml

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
_s11 = _load_chapter("s11_subagent")
ROOT = _s07.ROOT
Context = _s07.Context
Event = _s07.Event
deny_rm_plugin = _s07.deny_rm_plugin
fs_plugin = _s07.fs_plugin
persona_plugin = _s07.persona_plugin
require_client = _s07.require_client
local_shell_plugin = _s08.local_shell_plugin
sandbox_shell_plugin = _s08.sandbox_shell_plugin
tool_bash_plugin = _s08.tool_bash_plugin
approval_plugin = _s09.approval_plugin
fail_closed_plugin = _s09.fail_closed_plugin
agent_loop = _s10.agent_loop
skills_plugin = _s10.skills_plugin
subagent_plugin = _s11.subagent_plugin

PRESETS_DIR = ROOT / "presets"


def _catalog(approval_mode: str, sandbox_mode: str) -> dict[str, Callable[[Context], None]]:
    return {
        "persona": persona_plugin,
        "sandbox": sandbox_shell_plugin(sandbox_mode),
        "local_shell": local_shell_plugin,
        "bash": tool_bash_plugin,
        "fs": fs_plugin,
        "deny_rm": deny_rm_plugin,
        "fail_closed": fail_closed_plugin,
        "approval": approval_plugin(approval_mode),
        "skills": skills_plugin,
        "subagent": subagent_plugin,
    }


def load_preset_data(name: str) -> dict[str, Any]:
    path = PRESETS_DIR / f"{name}.yaml"
    if not path.is_file():
        known = sorted(p.stem for p in PRESETS_DIR.glob("*.yaml"))
        raise FileNotFoundError(f"unknown preset {name!r}. known: {known}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data.get("plugins"), list):
        raise ValueError(f"preset {name} must have a plugins list")
    return data


def boot_preset(name: str, approval_mode: str | None = None) -> Context:
    data = load_preset_data(name)
    mode = approval_mode or str(data.get("approval", "ask"))
    sandbox_mode = str(data.get("sandbox", "workspace-write"))
    catalog = _catalog(mode, sandbox_mode)
    ctx = Context()
    for item in data["plugins"]:
        plugin = catalog.get(item)
        if plugin is None:
            raise KeyError(f"preset {name} refers to unknown plugin {item!r}")
        ctx.plugin(plugin)
    ctx.preset_name = data.get("name", name)  # type: ignore[attr-defined]
    return ctx


def main() -> None:
    client = require_client()
    name = "standard"
    ctx = boot_preset(name)
    ctx.client = client  # type: ignore[attr-defined]
    log: list[Event] = []
    print(f"s12 preset  loaded={getattr(ctx, 'preset_name', name)}  tools={ctx.tools.names()}")
    print("Commands: /preset minimal  |  /preset standard")
    print("Empty line exits.\n")
    while True:
        try:
            query = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not query:
            return
        if query.startswith("/preset "):
            name = query.split(None, 1)[1].strip()
            try:
                ctx.dispose()
                ctx = boot_preset(name)
                ctx.client = client  # type: ignore[attr-defined]
            except (FileNotFoundError, KeyError, ValueError) as exc:
                print(f"  {exc}")
                continue
            print(f"  loaded={ctx.preset_name} tools={ctx.tools.names()}")  # type: ignore[attr-defined]
            continue
        answer = agent_loop(client, query, ctx, log)
        print(f"agent> {answer}\n")


if __name__ == "__main__":
    main()

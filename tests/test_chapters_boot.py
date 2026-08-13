"""Boot checks: compile every chapter, no-key chapters exit with setup help."""

from __future__ import annotations

import os
import py_compile
import subprocess
import sys

from helpers import REPO, load_chapter

CHAPTERS_WITH_CODE = [
    "s01_agent_loop",
    "s02_session_log",
    "s03_tool_registry",
    "s04_turn_step",
    "s05_prompt_assembly",
    "s06_mini_cordis",
    "s07_waterfall",
    "s08_capability_seam",
    "s09_approval",
    "s10_skills",
    "s11_subagent",
    "s12_preset",
    "s_full",
]


def test_all_chapter_code_compiles() -> None:
    for folder in CHAPTERS_WITH_CODE:
        path = REPO / folder / "code.py"
        py_compile.compile(str(path), doraise=True)


def test_all_chapter_modules_import() -> None:
    for folder in CHAPTERS_WITH_CODE:
        mod = load_chapter(folder)
        assert hasattr(mod, "main") or folder == "s_full"
        if folder != "s_full":
            assert hasattr(mod, "main")


def test_every_chapter_without_key_exits_with_setup_help() -> None:
    env = os.environ.copy()
    env["DEEPSEEK_API_KEY"] = "sk-..."
    for folder in CHAPTERS_WITH_CODE:
        proc = subprocess.run(
            [sys.executable, str(REPO / folder / "code.py")],
            cwd=str(REPO),
            input="",
            capture_output=True,
            text=True,
            timeout=30,
            env=env,
        )
        assert proc.returncode == 1, folder
        blob = proc.stdout + proc.stderr
        assert "DEEPSEEK_API_KEY" in blob, folder


def test_s_full_help_does_not_need_a_key() -> None:
    proc = subprocess.run(
        [sys.executable, str(REPO / "s_full" / "code.py"), "--help"],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert proc.returncode == 0
    assert "--ptc" in proc.stdout
    assert "--preset" in proc.stdout

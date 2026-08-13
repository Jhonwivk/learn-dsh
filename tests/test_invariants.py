"""Invariant checks that do not call the DeepSeek API."""

from __future__ import annotations

from helpers import REPO, load_chapter


s02 = load_chapter("s02_session_log")
s03 = load_chapter("s03_tool_registry")
s04 = load_chapter("s04_turn_step")
s05 = load_chapter("s05_prompt_assembly")
s06 = load_chapter("s06_mini_cordis")
s07 = load_chapter("s07_waterfall")
s08 = load_chapter("s08_capability_seam")
s09 = load_chapter("s09_approval")
s10 = load_chapter("s10_skills")
s11 = load_chapter("s11_subagent")
s12 = load_chapter("s12_preset")
s_full = load_chapter("s_full")


def test_session_log_round_trip() -> None:
    log: list = []
    s02.append(log, "user/message", content="list files", source="human")
    s02.append(
        log,
        "assistant/message",
        content="",
        tool_calls=[
            {
                "id": "call_1",
                "type": "function",
                "function": {"name": "bash", "arguments": '{"command": "ls"}'},
            }
        ],
    )
    s02.append(log, "tool/result", tool_call_id="call_1", name="bash", content="hello.txt")
    s02.append(log, "assistant/message", content="there is hello.txt", tool_calls=None)
    messages = s02.derive_messages(log)
    s02.assert_model_visible_is_logged(log, messages)
    roles = [m["role"] for m in messages if m["role"] != "system"]
    assert roles == ["user", "assistant", "tool", "assistant"]


def test_tool_registry_register_and_dispose() -> None:
    tools = s03.ToolRegistry()
    dispose = tools.register(
        "ping",
        "ping",
        {"type": "object", "properties": {}, "required": []},
        lambda: "pong",
    )
    assert tools.names() == ["ping"]
    assert tools.execute("ping", {}) == "pong"
    dispose()
    assert tools.names() == []
    assert "Unknown tool" in tools.execute("ping", {})


def test_safe_path_blocks_escape() -> None:
    try:
        s03.safe_path("../secret.txt")
    except PermissionError:
        return
    raise AssertionError("expected PermissionError")


def test_turn_numbering() -> None:
    log: list = []
    s04.append(log, "turn/start", turn=1)
    s04.append(log, "step/start", turn=1, step=1)
    s04.append(log, "step/end", turn=1, step=1)
    s04.append(log, "turn/end", turn=1, reason="natural_stop")
    assert s04.next_turn_number(log) == 2


def test_prompt_assemble_includes_live_tools() -> None:
    prompt = s05.SystemPrompt()
    tools = s05.ToolRegistry()
    prompt.register("persona", lambda: "You are a coding agent.")
    tools.register(
        "bash",
        "bash",
        {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
        lambda command: command,
    )
    text = prompt.assemble(tools)
    assert "You are a coding agent." in text
    assert "bash" in text
    tools._tools.pop("bash")
    text2 = prompt.assemble(tools)
    assert "bash" not in text2 or "(none)" in text2


def test_cordis_dispose_unregisters_tools() -> None:
    ctx = s06.boot(s06.persona_plugin, s06.bash_plugin, s06.fs_plugin)
    assert "write_file" in ctx.tools.names()
    assert "bash" in ctx.tools.names()
    assembled = ctx.prompt.assemble(ctx.tools)
    assert "write_file" in assembled
    ctx.dispose()
    assert ctx.tools.names() == []
    assert "write_file" not in ctx.prompt.assemble(ctx.tools)


def test_waterfall_skip_next_denies_rm() -> None:
    ctx = s07.boot(s07.persona_plugin, s07.bash_plugin, s07.deny_rm_plugin)
    out = ctx.tools.execute("bash", {"command": "rm -rf workspace"})
    assert "denied" in out.lower()
    out_ok = ctx.tools.execute("bash", {"command": "echo hello-from-test"})
    assert "hello-from-test" in out_ok


def test_sandbox_provider_blocks_outside_workspace_same_consumer() -> None:
    sandboxed = s08.boot_seam("sandbox", "workspace-write")
    local = s08.boot_seam("local")
    assert "bash" in sandboxed.tools.names()
    assert "bash" in local.tools.names()
    command = "echo hi > /tmp/dsh-learn-outside.txt"
    denied = sandboxed.tools.execute("bash", {"command": command})
    assert "denied" in denied.lower()
    assert type(sandboxed.shell).__name__ == "SandboxShell"
    assert type(local.shell).__name__ == "LocalShell"


def test_sandbox_readonly_blocks_write_hints() -> None:
    ctx = s08.boot_seam("sandbox", "read-only")
    out = ctx.tools.execute("bash", {"command": "touch scratch.txt"})
    assert "read-only" in out.lower() or "denied" in out.lower()


def test_approval_absent_is_fail_closed() -> None:
    ctx = s09.boot_approval("absent")
    out = ctx.tools.execute("write_file", {"path": "secret.txt", "content": "nope"})
    assert "denied" in out.lower()
    ctx.dispose()
    allowed = s09.boot_approval("allow")
    out = allowed.tools.execute("write_file", {"path": "ok-from-test.txt", "content": "yes"})
    assert out.startswith("wrote")


def test_skill_inject_lands_in_derived_user_message() -> None:
    ctx = s10.boot_skills("allow")
    body = s10.read_skill("demo-skill")
    ctx.pending_injects.append(f"[injected skill: demo-skill]\n{body}")
    log: list = []
    s10.flush_injects(log, ctx, turn=1)
    assert log[0]["kind"] == "user/message"
    assert log[0]["source"] == "inject"
    messages = s07.derive_messages(log, "system")
    blob = "\n".join(m.get("content") or "" for m in messages)
    assert "hello from injected skill" in blob


def test_subagent_lineage_does_not_copy_parent_history() -> None:
    parent: list = []
    child: list = []
    s07.append(parent, "user/message", content="parent-only-secret-phrase-xyz", source="human")
    s11.record_lineage_start(parent, "sub-1", "list files")
    s07.append(child, "user/message", content="list files", source="parent")
    s11.record_lineage_end(parent, "sub-1", "ok", child_events=1)
    s11.child_messages_exclude_parent(parent, child, "sys")
    assert any(e["kind"] == "subagent/start" for e in parent)
    assert any(e["kind"] == "subagent/end" for e in parent)
    assert all(e["kind"] != "subagent/start" for e in child)


def test_preset_yaml_selects_tool_rows() -> None:
    minimal = s12.boot_preset("minimal", approval_mode="allow")
    standard = s12.boot_preset("standard", approval_mode="allow")
    assert "bash" in minimal.tools.names()
    assert "write_file" not in minimal.tools.names()
    assert "load_skill" not in minimal.tools.names()
    assert "write_file" in standard.tools.names()
    assert "load_skill" in standard.tools.names()
    assert "spawn_subagent" in standard.tools.names()


def test_ptc_run_code_uses_same_execute_pipeline() -> None:
    ctx = s12.boot_preset("standard", approval_mode="allow")
    ctx.plugin(s_full.ptc_plugin)
    assert "run_code" in ctx.tools.names()
    out = ctx.tools.execute(
        "run_code",
        {"code": "print(write_file('ptc-hello.txt', 'from ptc'))\nprint(read_file('ptc-hello.txt'))"},
    )
    assert "wrote" in out
    assert "from ptc" in out
    denied = ctx.tools.execute(
        "run_code",
        {"code": "print(bash('echo hi > /tmp/dsh-ptc-outside.txt'))"},
    )
    assert "denied" in denied.lower()


def test_every_chapter_folder_has_readme_and_images() -> None:
    folders = [
        "s00_architecture_overview",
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
    for folder in folders:
        chapter = REPO / folder
        assert (chapter / "README.md").is_file(), folder
        assert (chapter / "README.en.md").is_file(), folder
        svgs = list((chapter / "images").glob("*.svg"))
        assert svgs, f"{folder} missing svg"
        if folder != "s00_architecture_overview":
            assert (chapter / "code.py").is_file(), folder

#!/usr/bin/env python3
"""Render teaching SVGs for each learn-dsh chapter. Run from repo root."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEAL = "#0f766e"
INK = "#111827"
MUTED = "#6b7280"
LINE = "#374151"
BG = "#f8fafc"
CARD = "#ffffff"
DENY = "#b91c1c"


def svg_wrap(w: int, h: int, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
  <rect width="{w}" height="{h}" fill="{BG}"/>
  {body}
</svg>
'''


def box(x, y, w, h, text, *, fill=CARD, stroke=INK, color=INK, size=13) -> str:
    lines = text.split("\n")
    if len(lines) == 1:
        inner = text
        text_y = f'y="{y + h / 2}" dominant-baseline="middle"'
    else:
        start = y + h / 2 - (len(lines) - 1) * 8
        inner = "".join(
            f'<tspan x="{x + w / 2}" y="{start + i * 16}">{line}</tspan>'
            for i, line in enumerate(lines)
        )
        text_y = 'y="0"'
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>
  <text x="{x + w / 2}" {text_y} text-anchor="middle" font-family="ui-sans-serif, system-ui, sans-serif" font-size="{size}" fill="{color}">{inner}</text>'''


def arrow(x1, y1, x2, y2, label="") -> str:
    mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
    lab = (
        f'<text x="{mid_x}" y="{mid_y - 8}" text-anchor="middle" font-size="11" fill="{MUTED}" font-family="ui-sans-serif, system-ui, sans-serif">{label}</text>'
        if label
        else ""
    )
    return f'''<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="1.6" marker-end="url(#arrow)"/>
  {lab}'''


def defs() -> str:
    return f'''<defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="{LINE}"/>
    </marker>
  </defs>'''


def row_flow(path: Path, boxes: list[str], labels: list[str] | None = None, w=840, h=220) -> None:
    n = len(boxes)
    bw, bh = 130, 64
    gap = (w - 80 - n * bw) / max(n - 1, 1)
    x0, y = 40, 78
    parts = [defs()]
    for i, text in enumerate(boxes):
        x = x0 + i * (bw + gap)
        parts.append(box(x, y, bw, bh, text, stroke=TEAL if i == n - 1 else INK))
        if i < n - 1:
            lab = labels[i] if labels and i < len(labels) else ""
            parts.append(arrow(x + bw, y + bh / 2, x + bw + gap, y + bh / 2, lab))
    path.write_text(svg_wrap(w, h, "\n  ".join(parts)), encoding="utf-8")


def write(folder: str, name: str, body: str, w=840, h=280) -> None:
    dest = ROOT / folder / "images" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(svg_wrap(w, h, body), encoding="utf-8")
    print("wrote", dest.relative_to(ROOT))


def main() -> None:
    # s00 map
    write(
        "s00_architecture_overview",
        "backbone.svg",
        defs()
        + box(40, 40, 180, 70, "Stage 1\n能干活的 loop", stroke=TEAL)
        + box(250, 40, 180, 70, "Stage 2\n不改 loop 的扩展")
        + box(460, 40, 180, 70, "Stage 3\n产品机制")
        + box(670, 40, 130, 70, "s_full\n可选 PTC")
        + arrow(220, 75, 250, 75)
        + arrow(430, 75, 460, 75)
        + arrow(640, 75, 670, 75)
        + box(40, 150, 760, 90, "背骨：会话日志 · 插件/effect · waterfall.next() · 能力缝 · preset yaml\n循环始终是：derive_messages(log) → 模型 → 工具 → 写回日志", size=14),
        h=270,
    )
    write(
        "s00_architecture_overview",
        "backbone.en.svg",
        defs()
        + box(40, 40, 180, 70, "Stage 1\nA loop that works", stroke=TEAL)
        + box(250, 40, 180, 70, "Stage 2\nExtend, don't edit while")
        + box(460, 40, 180, 70, "Stage 3\nProduct mechanisms")
        + box(670, 40, 130, 70, "s_full\noptional PTC")
        + arrow(220, 75, 250, 75)
        + arrow(430, 75, 460, 75)
        + arrow(640, 75, 670, 75)
        + box(40, 150, 760, 90, "Backbone: session log · plugin/effect · waterfall.next() · capability seam · preset yaml\nThe loop stays: derive_messages(log) → model → tools → append log", size=14),
        h=270,
    )

    row_flow(
        ROOT / "s01_agent_loop" / "images" / "agent-loop.svg",
        ["用户输入", "模型+bash", "有 tool_calls?", "执行 bash", "写回 messages"],
        ["", "", "是", ""],
    )
    row_flow(
        ROOT / "s01_agent_loop" / "images" / "agent-loop.en.svg",
        ["user input", "model+bash", "tool_calls?", "run bash", "append messages"],
        ["", "", "yes", ""],
    )

    write(
        "s02_session_log",
        "session-log.svg",
        defs()
        + box(40, 90, 200, 80, "仅追加 log[]\n唯一真源", stroke=TEAL)
        + arrow(240, 130, 300, 130, "derive_messages")
        + box(300, 90, 220, 80, "投影 messages\n送给模型")
        + arrow(520, 130, 580, 130)
        + box(580, 90, 220, 80, "新事件必须\nappend(log, …)")
        + box(40, 200, 760, 50, "运行时 assert：送进模型的非 system 消息都能从 log 重建", size=13),
        h=280,
    )
    write(
        "s02_session_log",
        "session-log.en.svg",
        defs()
        + box(40, 90, 200, 80, "append-only log[]\nsingle source of truth", stroke=TEAL)
        + arrow(240, 130, 300, 130, "derive_messages")
        + box(300, 90, 220, 80, "projected messages\nsent to the model")
        + arrow(520, 130, 580, 130)
        + box(580, 90, 220, 80, "new visible input\nmust append(log, …)")
        + box(40, 200, 760, 50, "Runtime assert: every non-system message is reconstructable from the log", size=13),
        h=280,
    )

    row_flow(
        ROOT / "s03_tool_registry" / "images" / "tool-registry.svg",
        ["register()", "schema+handler", "openai_tools()", "execute()", "disposer 卸载"],
    )
    row_flow(
        ROOT / "s03_tool_registry" / "images" / "tool-registry.en.svg",
        ["register()", "schema+handler", "openai_tools()", "execute()", "disposer unloads"],
    )

    write(
        "s04_turn_step",
        "turn-step.svg",
        defs()
        + box(40, 50, 760, 70, "turn：领到输入时打开，不再欠工作时关闭", stroke=TEAL)
        + box(80, 160, 200, 70, "step 1\n一次模型请求")
        + box(320, 160, 200, 70, "工具结果\n还欠工作")
        + box(560, 160, 200, 70, "step 2\n再一次模型请求")
        + arrow(280, 195, 320, 195)
        + arrow(520, 195, 560, 195),
        h=270,
    )
    write(
        "s04_turn_step",
        "turn-step.en.svg",
        defs()
        + box(40, 50, 760, 70, "turn: opens on input, closes when no work is owed", stroke=TEAL)
        + box(80, 160, 200, 70, "step 1\none model request")
        + box(320, 160, 200, 70, "tool results\nwork still owed")
        + box(560, 160, 200, 70, "step 2\nanother model request")
        + arrow(280, 195, 320, 195)
        + arrow(520, 195, 560, 195),
        h=270,
    )

    write(
        "s05_prompt_assembly",
        "prompt-assembly.svg",
        defs()
        + box(40, 80, 180, 80, "persona section")
        + box(240, 80, 180, 80, "cwd section")
        + box(440, 80, 180, 80, "live tool names")
        + arrow(220, 120, 240, 120)
        + arrow(420, 120, 440, 120)
        + box(40, 200, 760, 50, "每个 step：system = prompt.assemble(tools)  →  derive_messages(log, system)", stroke=TEAL),
        h=280,
    )
    write(
        "s05_prompt_assembly",
        "prompt-assembly.en.svg",
        defs()
        + box(40, 80, 180, 80, "persona section")
        + box(240, 80, 180, 80, "cwd section")
        + box(440, 80, 180, 80, "live tool names")
        + arrow(220, 120, 240, 120)
        + arrow(420, 120, 440, 120)
        + box(40, 200, 760, 50, "Every step: system = prompt.assemble(tools)  →  derive_messages(log, system)", stroke=TEAL),
        h=280,
    )

    write(
        "s06_mini_cordis",
        "mini-cordis.svg",
        defs()
        + box(40, 70, 200, 80, "plugin.apply(ctx)")
        + arrow(240, 110, 300, 110, "effect")
        + box(300, 70, 220, 80, "tools / prompt\n注册", stroke=TEAL)
        + arrow(520, 110, 580, 110, "dispose()")
        + box(580, 70, 220, 80, "逆序撤回\nschema 消失")
        + box(40, 190, 760, 50, "循环只看见 ctx.tools 和 ctx.prompt，不知道 fs 还在不在", size=13),
        h=270,
    )
    write(
        "s06_mini_cordis",
        "mini-cordis.en.svg",
        defs()
        + box(40, 70, 200, 80, "plugin.apply(ctx)")
        + arrow(240, 110, 300, 110, "effect")
        + box(300, 70, 220, 80, "tools / prompt\nregistrations", stroke=TEAL)
        + arrow(520, 110, 580, 110, "dispose()")
        + box(580, 70, 220, 80, "unwind reverse\nschema vanishes")
        + box(40, 190, 760, 50, "The loop only sees ctx.tools and ctx.prompt — not whether fs is mounted", size=13),
        h=270,
    )

    write(
        "s07_waterfall",
        "waterfall.svg",
        defs()
        + box(40, 80, 160, 70, "pre_execute")
        + box(240, 80, 160, 70, "next()?", stroke=TEAL)
        + box(440, 40, 160, 70, "handler")
        + box(440, 140, 160, 70, "denied\n(不调用 next)", stroke=DENY, color=DENY)
        + box(640, 80, 160, 70, "post_execute")
        + arrow(200, 115, 240, 115)
        + arrow(400, 100, 440, 75, "yes")
        + arrow(400, 130, 440, 175, "no")
        + arrow(600, 75, 640, 115),
        h=250,
    )
    write(
        "s07_waterfall",
        "waterfall.en.svg",
        defs()
        + box(40, 80, 160, 70, "pre_execute")
        + box(240, 80, 160, 70, "next()?", stroke=TEAL)
        + box(440, 40, 160, 70, "handler")
        + box(440, 140, 160, 70, "denied\n(skip next)", stroke=DENY, color=DENY)
        + box(640, 80, 160, 70, "post_execute")
        + arrow(200, 115, 240, 115)
        + arrow(400, 100, 440, 75, "yes")
        + arrow(400, 130, 440, 175, "no")
        + arrow(600, 75, 640, 115),
        h=250,
    )

    write(
        "s08_capability_seam",
        "capability-seam.svg",
        defs()
        + box(40, 40, 240, 80, "Definition\nctx.shell.run()", stroke=TEAL)
        + box(300, 40, 240, 80, "Provider\nLocalShell / SandboxShell")
        + box(560, 40, 240, 80, "Consumer\ntool_bash")
        + box(40, 160, 760, 70, "换 Provider = 换执行世界。bash 工具代码一行不改。", size=14),
        h=260,
    )
    write(
        "s08_capability_seam",
        "capability-seam.en.svg",
        defs()
        + box(40, 40, 240, 80, "Definition\nctx.shell.run()", stroke=TEAL)
        + box(300, 40, 240, 80, "Provider\nLocalShell / SandboxShell")
        + box(560, 40, 240, 80, "Consumer\ntool_bash")
        + box(40, 160, 760, 70, "Swap the provider, move the world. tool_bash does not change.", size=14),
        h=260,
    )

    write(
        "s09_approval",
        "approval.svg",
        defs()
        + box(40, 80, 180, 70, "mutating\ncall")
        + box(260, 80, 200, 70, "approval\nprovider?", stroke=TEAL)
        + box(500, 20, 180, 70, "ask / allow\n→ next()")
        + box(500, 140, 180, 70, "缺席 = deny", stroke=DENY, color=DENY)
        + arrow(220, 115, 260, 115)
        + arrow(460, 100, 500, 55)
        + arrow(460, 130, 500, 175)
        + box(40, 230, 760, 40, "循环只调用 ctx.tools.execute，从不 if 审批", size=13),
        h=290,
    )
    write(
        "s09_approval",
        "approval.en.svg",
        defs()
        + box(40, 80, 180, 70, "mutating\ncall")
        + box(260, 80, 200, 70, "approval\nprovider?", stroke=TEAL)
        + box(500, 20, 180, 70, "ask / allow\n→ next()")
        + box(500, 140, 180, 70, "absent = deny", stroke=DENY, color=DENY)
        + arrow(220, 115, 260, 115)
        + arrow(460, 100, 500, 55)
        + arrow(460, 130, 500, 175)
        + box(40, 230, 760, 40, "The loop only calls ctx.tools.execute — never if-branches on permission", size=13),
        h=290,
    )

    write(
        "s10_skills",
        "skills-inject.svg",
        defs()
        + box(40, 80, 200, 70, "SKILL.md 文件")
        + arrow(240, 115, 300, 115, "load_skill")
        + box(300, 80, 220, 70, "pending_injects")
        + arrow(520, 115, 580, 115, "flush")
        + box(580, 80, 220, 70, "user/message\nsource=inject", stroke=TEAL)
        + box(40, 190, 760, 50, "下一 step 的 derive_messages() 自然带上它。不是第二份 system 字符串。", size=13),
        h=270,
    )
    write(
        "s10_skills",
        "skills-inject.en.svg",
        defs()
        + box(40, 80, 200, 70, "SKILL.md file")
        + arrow(240, 115, 300, 115, "load_skill")
        + box(300, 80, 220, 70, "pending_injects")
        + arrow(520, 115, 580, 115, "flush")
        + box(580, 80, 220, 70, "user/message\nsource=inject", stroke=TEAL)
        + box(40, 190, 760, 50, "The next step's derive_messages() includes it. Not a second system string.", size=13),
        h=270,
    )

    write(
        "s11_subagent",
        "subagent-lineage.svg",
        defs()
        + box(40, 50, 340, 90, "父 log\nuser/message + lineage 事件", stroke=TEAL)
        + box(460, 50, 340, 90, "子 log = []\n只有任务，看不见父历史")
        + box(40, 170, 760, 70, "连接只有 subagent/start 和 subagent/end。scope 不继承。", size=14),
        h=270,
    )
    write(
        "s11_subagent",
        "subagent-lineage.en.svg",
        defs()
        + box(40, 50, 340, 90, "parent log\nuser/message + lineage events", stroke=TEAL)
        + box(460, 50, 340, 90, "child log = []\ntask only; no parent history")
        + box(40, 170, 760, 70, "The only link is subagent/start and subagent/end. Scope is not inherited.", size=14),
        h=270,
    )

    write(
        "s12_preset",
        "preset.svg",
        defs()
        + box(40, 70, 240, 80, "minimal.yaml\nbash only")
        + box(300, 70, 240, 80, "standard.yaml\nfs+审批+skills", stroke=TEAL)
        + box(560, 70, 240, 80, "同一 agent_loop")
        + box(40, 180, 760, 50, "换 preset = dispose() + boot_preset(name)。没有第二个 while。", size=13),
        h=260,
    )
    write(
        "s12_preset",
        "preset.en.svg",
        defs()
        + box(40, 70, 240, 80, "minimal.yaml\nbash only")
        + box(300, 70, 240, 80, "standard.yaml\nfs+approval+skills", stroke=TEAL)
        + box(560, 70, 240, 80, "same agent_loop")
        + box(40, 180, 760, 50, "Switching presets = dispose() + boot_preset(name). No second while.", size=13),
        h=260,
    )

    write(
        "s_full",
        "system.svg",
        defs()
        + box(40, 40, 160, 60, "preset yaml")
        + box(220, 40, 160, 60, "plugins")
        + box(400, 40, 160, 60, "agent_loop", stroke=TEAL)
        + box(580, 40, 220, 60, "optional run_code")
        + arrow(200, 70, 220, 70)
        + arrow(380, 70, 400, 70)
        + arrow(560, 70, 580, 70)
        + box(40, 140, 760, 90, "run_code 的 bash/read/write/edit/load_skill\n调用同一条 ctx.tools.execute 管线（审批、sandbox、deny_rm）", size=14),
        h=260,
    )
    write(
        "s_full",
        "system.en.svg",
        defs()
        + box(40, 40, 160, 60, "preset yaml")
        + box(220, 40, 160, 60, "plugins")
        + box(400, 40, 160, 60, "agent_loop", stroke=TEAL)
        + box(580, 40, 220, 60, "optional run_code")
        + arrow(200, 70, 220, 70)
        + arrow(380, 70, 400, 70)
        + arrow(560, 70, 580, 70)
        + box(40, 140, 760, 90, "run_code helpers bash/read/write/edit/load_skill\ncall the same ctx.tools.execute pipeline (approval, sandbox, deny_rm)", size=14),
        h=260,
    )

    # also copy row_flow outputs notice
    for folder, name in [
        ("s01_agent_loop", "agent-loop.svg"),
        ("s03_tool_registry", "tool-registry.svg"),
    ]:
        print("row", folder, name)


if __name__ == "__main__":
    main()

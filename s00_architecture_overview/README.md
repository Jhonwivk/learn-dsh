# s00: 架构地图 — 先看整图再动手

[English](README.en.md) · [中文](README.md)

`s00` → [s01](../s01_agent_loop/) → s02 → s03 → … → [s_full](../s_full/)

> *「先看整图再动手」*
>
> **Harness 层**：整门课的依赖顺序，不是产品宣传顺序。

---

## 问题

你打开 [deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)，看到约 49 组、219 个 TypeScript 包。Cordis、capability seam、session log、preset、PTC 同时出现。如果没有一张**依赖顺序图**，这些词会变成并列的功能列表，而不是一层叠一层的背骨。

本仓库不是把那 219 个包缩成 Python。它重建的是 **设计背骨**：没有这些机制，后面的权限、preset、PTC 都只是词汇。

---

## 解决方案

![背骨地图](images/backbone.svg)

Agent 产品 = **模型 + Harness**。Agency（感知、推理、行动）来自模型训练；Harness 是模型在编码环境里的双手、眼睛和围栏。公式与 [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code) 相同，DSH 的实现选择不同。

DeepSeek 用 **极简模式**（持久 bash + 编辑器）跑 V4-Flash 的 Code Agent 基准。s01 从更小的表面开始：一个 loop、一个 bash。从 s02 起加上 DSH 真正与众不同的东西。

---

## 四段课为什么这样排

1. **Stage 1（s01–s05）** 先做一个真的单 agent 循环：能调模型、能跑工具、状态有真源。
2. **Stage 2（s06–s09）** 让循环可扩展、可替换执行世界，但 **不改 `while`**。
3. **Stage 3（s10–s12）** 把会话工作升级成 DSH 的产品机制：skill、子 agent、preset。
4. **`s_full`** 合在一起；`--ptc` 才打开 Code Mode。

如果还不理解 `用户输入 → 模型 → 工具 → 写回日志 → 下一步`，权限和 preset 都会变成断线的名词。

---

## DSH 背骨（对照官方 architecture.md）

| 背骨 | 官方位置 | 本课 |
|---|---|---|
| 一个 loop + bash | 极简模式之前 | [s01](../s01_agent_loop/) |
| 仅追加会话日志，`deriveMessages()` | `ctx.sessions` | [s02](../s02_session_log/) |
| 工具注册返回 disposer | `ctx.tools` | [s03](../s03_tool_registry/) |
| turn / step | 轮次流程 | [s04](../s04_turn_step/) |
| 每步组装 prompt sections + tool schemas | `ctx.systemPrompt` | [s05](../s05_prompt_assembly/) |
| 一切皆插件，注册可逆 | Cordis | [s06](../s06_mini_cordis/) |
| waterfall 必须 `next()` | `agent/pre-step`、`tools/*` | [s07](../s07_waterfall/) |
| 能力缝三角色 | capability seam | [s08](../s08_capability_seam/) |
| 审批挂在执行前 | `ctx.approval` | [s09](../s09_approval/) |
| skill 按需写入日志 | `agent.inject` | [s10](../s10_skills/) |
| 子 agent 独立日志 | `ctx.subagents` | [s11](../s11_subagent/) |
| preset 是 yaml | agent preset | [s12](../s12_preset/) |

---

## 三不原则

1. **先做最小正确版本。** 子 agent 第一天只需要：父定义子任务、子有自己的 log、子返回摘要。
2. **先定义名词再使用。** 见上表。生产细节（Typert RPC、Host/Client 双 `ts.Program`、Landlock ABI、Web GUI slot）不进主线。
3. **外围复杂度不许冒充核心机制。** 打包发布、遥测、双语 merge driver 不教。

---

## 每章文件夹里有什么

和 [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code) 现行主线一样：

```
s01_agent_loop/
  README.md        # 中文叙事
  README.en.md     # English
  code.py          # 可独立运行
  images/          # SVG 图
```

s00 没有 `code.py`，只负责地图。

---

## 怎么学

```sh
cd learn-dsh
pip install -r requirements.txt
cp .env.example .env    # 填入 DEEPSEEK_API_KEY
python s01_agent_loop/code.py
```

无 key 时打印配置说明并退出，不 mock 循环。Agent 默认只改 `./workspace`。

不联网检查：

```sh
pytest tests/test_invariants.py tests/test_chapters_boot.py
```

下一课：[s01 循环](../s01_agent_loop/) — 一个工具 + 一个循环。

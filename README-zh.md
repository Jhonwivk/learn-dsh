# Learn DSH — DeepSeek Harness 工程课

[English](./README.md) | [中文](./README-zh.md)

教学 nano-harness。不是 DeepSeek 官方仓库，也不是 219 个包的缩小版。

生产请用：

```sh
npx @deepseek-ai/dsh web
```

源码与架构：[deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)

教学形式参照 [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code) 现行主线：**每一章一个文件夹**（中英 README、可跑的 `code.py`、SVG 图）、每一课加一层、**不改 loop**。课程内容按 DSH 的设计背骨重排。

## Agency 来自模型。Agent 产品 = 模型 + Harness

**Agency — 感知、推理、行动 — 来自模型训练，不是来自编排代码。** 能干活的产品需要两半：模型是驾驶者，harness 是载具。本仓库教你造载具。

DeepSeek 在 2026-07-31 用 **Harness 极简模式**（持久 bash + 编辑器）跑 V4-Flash 的 Code Agent 基准。这不是谦虚，是把分数尽量归因于模型。本课从同一起点出发：s01 只有 loop 和 bash；从 s02 起加上 DSH 真正与众不同的东西。

```
Harness = Tools + Knowledge + Observation + Action Interfaces + Permissions
```

## 学习路线

```mermaid
flowchart TB
  s00[s00 地图]
  subgraph stage1 [Stage1 能干活]
    s01[s01 loop加bash]
    s02[s02 会话日志]
    s03[s03 工具注册表]
    s04[s04 Turn和Step]
    s05[s05 Prompt组装]
  end
  subgraph stage2 [Stage2 不改loop的扩展]
    s06[s06 迷你Cordis]
    s07[s07 Waterfall]
    s08[s08 能力缝]
    s09[s09 审批挂pre-execute]
  end
  subgraph stage3 [Stage3 DSH产品机制]
    s10[s10 Skills注入日志]
    s11[s11 Subagent独立log]
    s12[s12 Preset组合]
  end
  sfull[s_full PTC可选]
  s00 --> s01 --> s02 --> s03 --> s04 --> s05 --> s06 --> s07 --> s08 --> s09 --> s10 --> s11 --> s12 --> sfull
```

| 章 | 文件夹 | Motto |
|---|---|---|
| [s00](./s00_architecture_overview/) | `s00_architecture_overview/` | 先看整图再动手 |
| [s01](./s01_agent_loop/) | `s01_agent_loop/` | One loop and Bash is all you need |
| [s02](./s02_session_log/) | `s02_session_log/` | 模型可见即已记录 |
| [s03](./s03_tool_registry/) | `s03_tool_registry/` | 加工具 = 注册，不是改 loop |
| [s04](./s04_turn_step/) | `s04_turn_step/` | 一轮多步，步是一次模型请求 |
| [s05](./s05_prompt_assembly/) | `s05_prompt_assembly/` | 每步重装前缀 |
| [s06](./s06_mini_cordis/) | `s06_mini_cordis/` | 一切皆插件 |
| [s07](./s07_waterfall/) | `s07_waterfall/` | Waterfall 必须 `next()` |
| [s08](./s08_capability_seam/) | `s08_capability_seam/` | 缝是三角色，换 Provider 即换世界 |
| [s09](./s09_approval/) | `s09_approval/` | 审批是事件，不是 loop 里的 if |
| [s10](./s10_skills/) | `s10_skills/` | 知识按需写入日志 |
| [s11](./s11_subagent/) | `s11_subagent/` | 子 agent 独立日志，scope 不继承 |
| [s12](./s12_preset/) | `s12_preset/` | Preset 是一份 yaml，不是新循环 |
| [s_full](./s_full/) | `s_full/` | 可选 `--ptc`：一次程序调度多工具 |

先读 [s00 地图](./s00_architecture_overview/)。

## 每章文件夹

```
s01_agent_loop/
  README.md         # 中文叙事（问题 / 方案 / 怎么工作 / 试一下 / 对照官方）
  README.en.md      # English
  code.py           # python s01_agent_loop/code.py
  images/           # SVG
```

## 怎么跑

```sh
cd learn-dsh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # 填入 DEEPSEEK_API_KEY

python s01_agent_loop/code.py
python s_full/code.py --ptc --approval allow
```

Agent 只允许改 `./workspace`。无 key 时打印配置说明并退出，不 mock 充数。

```sh
pytest tests/test_invariants.py tests/test_chapters_boot.py
```

## 和官方 DSH 的关系

| | 本仓库 | 官方 deepseek-harness |
|---|---|---|
| 目的 | 把背骨讲清楚 | 能上产品的编码 agent |
| 形态 | 一章一文件夹的 Python | 49 组 / 219 个 TypeScript 包 |
| 循环 | 刻意不改 | `dsh-agent-loop` 可整颗替换 |
| 运行 | `python s01_agent_loop/code.py` | `npx @deepseek-ai/dsh web` |

MIT。非官方、非附属。

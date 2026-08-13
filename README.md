# Learn DSH — Harness Engineering for DeepSeek Harness

[English](./README.md) | [中文](./README-zh.md)

An unofficial teaching nano-harness. Not a shrink-wrap of DeepSeek's 219 packages.

For production:

```sh
npx @deepseek-ai/dsh web
```

Upstream: [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)

Pedagogy follows the current [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code) track: **one folder per chapter** (bilingual README, runnable `code.py`, SVG diagrams), one mechanism per lesson, **do not change the loop**. The curriculum is remapped onto DeepSeek Harness's design backbone.

## Agency comes from the model. An agent product = Model + Harness

**Agency — perceive, reason, act — is trained, not orchestrated.** The model is the driver. The harness is the vehicle. This repo teaches you to build the vehicle.

DeepSeek ran V4-Flash Code Agent benchmarks on **Harness minimal mode** (persistent bash + editor). This course starts at the same place — s01 is one loop and bash — then adds what actually makes DSH different.

```
Harness = Tools + Knowledge + Observation + Action Interfaces + Permissions
```

## Learning path

```mermaid
flowchart TB
  s00[s00 map]
  subgraph stage1 [Stage1 can work]
    s01[s01 loop plus bash]
    s02[s02 session log]
    s03[s03 tool registry]
    s04[s04 turn and step]
    s05[s05 prompt assembly]
  end
  subgraph stage2 [Stage2 extend without editing the loop]
    s06[s06 mini Cordis]
    s07[s07 waterfall]
    s08[s08 capability seam]
    s09[s09 approval on pre-execute]
  end
  subgraph stage3 [Stage3 DSH product mechanisms]
    s10[s10 skills inject into the log]
    s11[s11 subagent own log]
    s12[s12 yaml preset]
  end
  sfull[s_full optional PTC]
  s00 --> s01 --> s02 --> s03 --> s04 --> s05 --> s06 --> s07 --> s08 --> s09 --> s10 --> s11 --> s12 --> sfull
```

| Ch | Folder | Motto |
|---|---|---|
| [s00](./s00_architecture_overview/) | `s00_architecture_overview/` | Look at the whole picture first |
| [s01](./s01_agent_loop/) | `s01_agent_loop/` | One loop and Bash is all you need |
| [s02](./s02_session_log/) | `s02_session_log/` | Model-visible means logged |
| [s03](./s03_tool_registry/) | `s03_tool_registry/` | Adding a tool is a registration |
| [s04](./s04_turn_step/) | `s04_turn_step/` | A step is one model request |
| [s05](./s05_prompt_assembly/) | `s05_prompt_assembly/` | Reassemble the prefix every step |
| [s06](./s06_mini_cordis/) | `s06_mini_cordis/` | Everything is a plugin |
| [s07](./s07_waterfall/) | `s07_waterfall/` | Listeners must call `next()` |
| [s08](./s08_capability_seam/) | `s08_capability_seam/` | Three roles; swap the provider |
| [s09](./s09_approval/) | `s09_approval/` | Approval is an event, not an if |
| [s10](./s10_skills/) | `s10_skills/` | Knowledge is written into the log |
| [s11](./s11_subagent/) | `s11_subagent/` | Child agents get their own log |
| [s12](./s12_preset/) | `s12_preset/` | A preset is yaml, not a new loop |
| [s_full](./s_full/) | `s_full/` | Optional `--ptc`: one program, many tools |

Start with [s00 Architecture Overview](./s00_architecture_overview/README.en.md).

## Chapter folder layout

```
s01_agent_loop/
  README.md         # Chinese narrative
  README.en.md      # English
  code.py           # python s01_agent_loop/code.py
  images/           # SVG
```

## Run

```sh
cd learn-dsh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # set DEEPSEEK_API_KEY

python s01_agent_loop/code.py
python s_full/code.py --ptc --approval allow
```

Agents may only mutate `./workspace`. Without a key the process prints setup help and exits — no fake loop.

```sh
pytest tests/test_invariants.py tests/test_chapters_boot.py
```

## Relation to official DSH

| | This repo | Official deepseek-harness |
|---|---|---|
| Purpose | Make the backbone legible | Ship a coding agent |
| Shape | One folder per chapter | 49 groups / 219 TypeScript packages |
| Loop | Intentionally unchanged | `dsh-agent-loop` is swappable |
| Run | `python s01_agent_loop/code.py` | `npx @deepseek-ai/dsh web` |

MIT. Unofficial. Not affiliated with DeepSeek.

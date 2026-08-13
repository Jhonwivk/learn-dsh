# s00: Architecture map — look at the whole picture first

[English](README.en.md) · [中文](README.md)

`s00` → [s01](../s01_agent_loop/) → s02 → s03 → … → [s_full](../s_full/)

> *Look at the whole picture before you type*
>
> **Harness layer**: the dependency order of this course, not a product pitch.

---

## The problem

Open [deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) and you see ~49 groups / 219 TypeScript packages. Cordis, capability seams, the session log, presets, and PTC show up at once. Without a **dependency-order map**, those words become a feature list instead of a backbone stacked one layer at a time.

This repo is not a Python shrink-wrap of those 219 packages. It rebuilds the **design backbone**. Without these mechanisms, permissions, presets, and PTC are just vocabulary.

---

## The solution

![Backbone map](images/backbone.en.svg)

An agent product = **model + harness**. Agency (perceive, reason, act) is trained. The harness is the model's hands, eyes, and fence in a coding environment. The formula matches [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code); DSH's implementation choices differ.

DeepSeek ran V4-Flash Code Agent benchmarks on **minimal mode** (persistent bash + editor). s01 starts even smaller: one loop, one bash. From s02 onward we add what actually makes DSH different.

---

## Why four stages

1. **Stage 1 (s01–s05)** — a real single-agent loop: model, tools, a source of truth.
2. **Stage 2 (s06–s09)** — make the loop extensible and swappable **without editing `while`**.
3. **Stage 3 (s10–s12)** — product mechanisms: skills, subagents, presets.
4. **`s_full`** — put them together; `--ptc` is the only switch that turns on Code Mode.

If you do not yet understand `user input → model → tools → append log → next step`, permissions and presets will be disconnected nouns.

---

## DSH backbone (vs official architecture.md)

| Backbone | Upstream home | Lesson |
|---|---|---|
| One loop + bash | Before minimal mode | [s01](../s01_agent_loop/) |
| Append-only session log, `deriveMessages()` | `ctx.sessions` | [s02](../s02_session_log/) |
| Tool register returns a disposer | `ctx.tools` | [s03](../s03_tool_registry/) |
| turn / step | Turn flow | [s04](../s04_turn_step/) |
| Reassemble prompt sections + tool schemas every step | `ctx.systemPrompt` | [s05](../s05_prompt_assembly/) |
| Everything is a plugin; registration is reversible | Cordis | [s06](../s06_mini_cordis/) |
| Waterfall must `next()` | `agent/pre-step`, `tools/*` | [s07](../s07_waterfall/) |
| Capability seam, three roles | capability seam | [s08](../s08_capability_seam/) |
| Approval hangs off pre-execute | `ctx.approval` | [s09](../s09_approval/) |
| Skills written into the log on demand | `agent.inject` | [s10](../s10_skills/) |
| Child agents get their own log | `ctx.subagents` | [s11](../s11_subagent/) |
| A preset is yaml | agent preset | [s12](../s12_preset/) |

---

## Three don'ts

1. **Ship the smallest correct version first.** Day-one subagents only need: parent defines a task, child has its own log, child returns a summary.
2. **Name a thing before you use it.** See the table. Production details (Typert, dual `ts.Program`, Landlock, Web slots) stay off the main line.
3. **Peripheral complexity must not impersonate a core mechanism.** Packaging, telemetry, bilingual merge drivers are out of scope.

---

## What each chapter folder contains

Same shape as the current [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code) track:

```
s01_agent_loop/
  README.md        # Chinese narrative
  README.en.md     # English
  code.py          # standalone runnable
  images/          # SVG diagrams
```

s00 has no `code.py` — it is the map.

---

## How to study

```sh
cd learn-dsh
pip install -r requirements.txt
cp .env.example .env    # set DEEPSEEK_API_KEY
python s01_agent_loop/code.py
```

Without a key the process prints setup help and exits — no fake loop. Agents may only mutate `./workspace`.

```sh
pytest tests/test_invariants.py tests/test_chapters_boot.py
```

Next: [s01 The Agent Loop](../s01_agent_loop/).

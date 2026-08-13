# s05: Prompt Assembly — Reassemble the prefix every step

[English](README.en.md) · [中文](README.md)

s03 → [s04](../s04_turn_step/) → `s05` → [s06](../s06_mini_cordis/) → … → [s_full](../s_full/)

> *Reassemble the prefix every step*
>
> **Harness layer**: the system prompt is registered sections, not a frozen string.

---

## The problem

s04's system string is a constant. After a disposer removes a tool, OpenAI `tools=` has changed, but the model may still read "you can use write_file" in stale prose. Persona, cwd, skill catalogs, and permission notes all move as plugins come and go.

---

## The solution

![Prompt assembly](images/prompt-assembly.en.svg)

`SystemPrompt` collects named sections. Every **step** calls `assemble(tools)`: render each section, then append live tool names.

The loop still does not know which sections exist. The system text is **not** part of the session log — it is recomputed. The log remains the source of truth for user / assistant / tool; the prefix is "the world as of this step".

---

## What changed from s04

| Piece | Before (s04) | After (s05) |
|---|---|---|
| System | constant | `SystemPrompt` sections |
| Tool list | only `tools=` | also in the prefix |
| Assembly | once at startup | every step |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s05_prompt_assembly/code.py
```

Ask "what tools do you have?" — schema and prefix should agree.

End of Stage 1.

---

## vs official DSH

Official `ctx.systemPrompt` collects plugin sections and live tool schemas every step. This lesson is that timing, in a tiny `register(name, render)`.

---

## What's next

Registrations are still process-global.

→ [s06 Mini Cordis](../s06_mini_cordis/)

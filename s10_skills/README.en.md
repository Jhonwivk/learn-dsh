# s10: Skills — Knowledge is written into the log on demand

[English](README.en.md) · [中文](README.md)

s08 → [s09](../s09_approval/) → `s10` → [s11](../s11_subagent/) → [s12](../s12_preset/) → [s_full](../s_full/)

> *Knowledge is written into the log on demand*
>
> **Harness layer**: a skill is a file; loading it is `user/message` with `source=inject`.

---

## The problem

Stuffing "how to write the demo greeting" into the system prompt bills every step and decouples "did the model see it this turn?". DSH's `agent.inject` does not keep a second system string: loading knowledge appends a model-visible user message to the **session log**.

---

## The solution

![Skills inject](images/skills-inject.en.svg)

`load_skill` only enqueues. The loop flushes after `step/start`, before the model call. The while condition did not change.

On disk: `skills/<name>/SKILL.md` — same convention as Claude Code / DSH.

REPL: `/skill demo-skill` queues, then a user line opens a turn.

---

## What changed from s09

| Piece | Before (s09) | After (s10) |
|---|---|---|
| Knowledge | prompt sections | `SKILL.md` files |
| Load | none | inject into the log |
| Source of truth | still the log | inject is a log event too |
| Loop | unchanged | plus a flush |

---

## Try it

```sh
python s10_skills/code.py
```

`Load the demo-skill and follow it.` Workspace should gain `hello-from-skill.txt`.

---

## vs official DSH

Skill loads enter the session log (inject). Teaching version: `user/message` with `source=inject`. Same invariant: model-visible means logged.

---

## What's next

A child that shares the parent log sees the whole gossip.

→ [s11 Subagent](../s11_subagent/)

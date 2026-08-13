# s04: Turn / Step — A step is one model request

[English](README.en.md) · [中文](README.md)

s02 → [s03](../s03_tool_registry/) → `s04` → [s05](../s05_prompt_assembly/) → … → [s_full](../s_full/)

> *A turn is many steps; a step is one model request*
>
> **Harness layer**: make "work still owed" a structure in the log.

---

## The problem

The user says one sentence. The model may `read_file`, then `edit_file`, then speak. How many model requests is that? How many user turns?

If the log only has user / assistant / tool, replay cannot tell "step two of the same utterance" from "the user spoke again". Billing, rate limits, and compaction need the official nouns.

---

## The solution

![Turn and Step](images/turn-step.en.svg)

- **Step** = **one** model request + the tools it called
- **Turn** = zero or more steps: opens when input arrives, closes when no work is owed

If tools ran and the model still needs the results, open the next step **in the same turn**. When `tool_calls` stop, the turn ends with `natural_stop`.

`derive_messages` still projects only user / assistant / tool. Control events are for replay and UI.

The loop body is still derive → model → tools. Only the log grew structure.

---

## What changed from s03

| Piece | Before (s03) | After (s04) |
|---|---|---|
| Turn | implicit | `turn/start` … `turn/end` |
| Step | implicit | `step/start` … `step/end` |
| Work owed | while continues | next step, same turn |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s04_turn_step/code.py
```

Give a multi-tool task and watch `step` increase inside one turn.

---

## vs official DSH

Official flow: claim input → open turn → open step while work is owed → model + tools → `natural_stop`. This lesson skips claim queues and preemption; it only writes the lifecycle into the log.

---

## What's next

The system prompt is still a frozen string.

→ [s05 Prompt Assembly](../s05_prompt_assembly/)

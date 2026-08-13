# s02: Session Log — Model-visible means logged

[English](README.en.md) · [中文](README.md)

[s00](../s00_architecture_overview/) → [s01](../s01_agent_loop/) → `s02` → [s03](../s03_tool_registry/) → … → [s_full](../s_full/)

> *Model-visible means logged*
>
> **Harness layer**: the append-only session log — DSH's only source of truth.

---

## The problem

s01 kept state in `messages[]`. Convenient with the OpenAI SDK — until you:

- **Replay** a session in a UI that wants events, not a Chat Completions array
- **Fork** a child agent: copy messages, or copy "what happened"?
- **Compact**: after a summary is written, do the raw tool outputs still exist?
- **Inject**: where do skills and system notices land so that "the model saw them"?

DSH's choice: do not keep a second `messages` store.

---

## The solution

![Session log](images/session-log.en.svg)

The append-only `log` is the only store. Model history is **projected** with `derive_messages(log)`. Every message sent to the model must be reconstructable from the log. `assert_model_visible_is_logged` pins that down at runtime.

The `while` did not change. Where the state lives did.

| kind | Who writes it | In derive? |
|---|---|---|
| `user/message` | Human (and later, inject) | yes, `role=user` |
| `assistant/message` | One model reply, including `tool_calls` | yes |
| `tool/call` | Before execute | no (UI / replay) |
| `tool/result` | After execute | yes, `role=tool` |

---

## What changed from s01

| Piece | Before (s01) | After (s02) |
|---|---|---|
| Source of truth | `messages[]` | append-only `log` |
| Model input | the list itself | `derive_messages(log)` |
| Invariant | none | projection equals non-system messages sent |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s02_session_log/code.py
```

```sh
pytest tests/test_invariants.py -k session_log
```

---

## vs official DSH

Official `ctx.sessions`: a session is append-only `SessionEvent[]`; `deriveMessages()` is a projection. `agent.inject` writes `user/message` into the log rather than mutating a system string. This lesson is the smallest runnable version of that rule.

---

## What's next

With only bash, reading a file means `cat`. Truncation and escaping will bite you.

→ [s03 Tool Registry](../s03_tool_registry/)

# s11: Subagent — A child agent gets its own log

[English](README.en.md) · [中文](README.md)

s09 → [s10](../s10_skills/) → `s11` → [s12](../s12_preset/) → [s_full](../s_full/)

> *A child agent gets its own log; scope is not inherited*
>
> **Harness layer**: parent and child connect only through lineage data.

---

## The problem

If "list files and summarize" runs on the parent log, tool noise pollutes the parent. Slicing `messages[]` looks cheap, then parent injects, compaction, and approval leak down — that is scope inheritance.

Official: a child session is a **new log**. Lineage is data (who spawned whom, the task, the summary), not a shared scope.

---

## The solution

![Subagent lineage](images/subagent-lineage.en.svg)

Child: `log = []`, same plugins (so it has tools), cannot see parent `user/message`. Parent only appends `subagent/start` and `subagent/end`.

The loop is still s10's `agent_loop`. `spawn_subagent` is an ordinary tool. The child does not get `spawn_subagent` (no nested fan-out in the lesson). Child approval is `allow` so it is not stuck on y/N.

```
/spawn List files in the workspace and return names only.
```

---

## What changed from s10

| Piece | Before (s10) | After (s11) |
|---|---|---|
| Session | one log | parent + child |
| Connection | none | lineage events |
| Tools | no spawn | `spawn_subagent` |
| Loop | unchanged | child reuses the same function |

---

## Try it

```sh
python s11_subagent/code.py
pytest tests/test_invariants.py -k subagent
```

---

## vs official DSH

Official `ctx.subagents`: own session, scopes do not inherit. This lesson skips queues, cancel, and budgets.

---

## What's next

standard vs minimal should not be two Python loops.

→ [s12 Preset](../s12_preset/)

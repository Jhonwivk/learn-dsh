# s07: Waterfall — Listeners must call `next()`

[English](README.en.md) · [中文](README.md)

s05 → [s06](../s06_mini_cordis/) → `s07` → [s08](../s08_capability_seam/) → … → [s_full](../s_full/)

> *Waterfall listeners must call `next()`*
>
> **Harness layer**: around-middleware — policy inserts into the execute pipeline, not the while.

---

## The problem

Deny `rm -rf`, audit, truncate huge output — none of that should edit the loop. If every policy is an `if` inside `execute()`, the tool function becomes a policy dump, and unloading a plugin cannot withdraw the policy.

---

## The solution

![Waterfall](images/waterfall.en.svg)

Listener signature: `(value, next)`. Call `next()` to pass a (possibly mutated) value downstream. **Skip `next()` to short-circuit.**

```
pre_execute → real handler → post_execute
```

This lesson's example: if bash contains `rm -rf`, the gate does not call `next()`. The string `denied by policy` is still logged as `tool/result` — the model sees the refusal; the loop does not know there is a policy.

`agent/pre-step` runs before `user/message` is logged. This lesson defaults to pass-through.

---

## What changed from s06

| Piece | Before (s06) | After (s07) |
|---|---|---|
| Execute | `handler(**args)` | pre → handler → post |
| Policy | none | `deny_rm_plugin` |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s07_waterfall/code.py
```

Ask for `rm -rf` (denied) then `echo hello` (allowed).

---

## vs official DSH

Official events are waterfalls: listeners must `next()`. `tools/execute` is wrapped by `pre-execute` / `post-execute`. This lesson is that semantics in one `Waterfall` class.

---

## What's next

If the bash execution world is hardcoded in the tool, swapping worlds means editing the tool.

→ [s08 Capability Seam](../s08_capability_seam/)

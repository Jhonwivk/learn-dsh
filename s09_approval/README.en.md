# s09: Approval — Approval is an event, not an if in the loop

[English](README.en.md) · [中文](README.md)

s07 → [s08](../s08_capability_seam/) → `s09` → [s10](../s10_skills/) → … → [s_full](../s_full/)

> *Approval is an event, not an if in the loop*
>
> **Harness layer**: fail-closed policy on `tools/pre-execute`.

---

## The problem

Should writes ask a human? If the loop grows `if mutating: input()`, every new policy edits the while, and tests cannot unmount the approver. Official semantics are stricter: **without an approval provider, mutating calls deny** (fail-closed).

---

## The solution

![Approval](images/approval.en.svg)

1. **Absence = deny.** No provider → `write_file` / `edit_file` and "looks like it mutates the world" bash are denied.
2. **The provider decides how to ask.** `ask` reads y/N; `allow` is YOLO.

The loop still only calls `ctx.tools.execute`. Denials are `tool/result`.

```
/ask     prompt on each mutating call
/allow   auto-allow
/absent  unmount the provider → every write is deny
```

Two `pre_execute` listeners: `fail_closed_plugin` checks `ctx.approval_present`; `approval_plugin` sets it and asks or allows.

---

## What changed from s08

| Piece | Before (s08) | After (s09) |
|---|---|---|
| Writes | sandbox fences paths | plus a human gate |
| Absence | none | fail-closed |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s09_approval/code.py
pytest tests/test_invariants.py -k approval
```

---

## vs official DSH

Official `ctx.approval` resolves ask before monotonic guards. This lesson keeps "hangs off pre-execute" and "absent = deny", not a full rule engine.

---

## What's next

Workflow knowledge should not live in an immortal system string.

→ [s10 Skills](../s10_skills/)

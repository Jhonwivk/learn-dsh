# s08: Capability Seam — Three roles; swap the provider

[English](README.en.md) · [中文](README.md)

s06 → [s07](../s07_waterfall/) → `s08` → [s09](../s09_approval/) → … → [s_full](../s_full/)

> *A seam is three roles; swap the provider, move the world*
>
> **Harness layer**: Service Definition / Provider / Consumer.

---

## The problem

s07 bash is a local `subprocess`. cwd is workspace, but `echo hi > /tmp/x` still writes outside. If you bake "block absolute paths" into `tool_bash`, Docker / sandbox / SSH all require editing the tool. Official wording: that is not an interface, it is a **capability seam**, complete only with three roles.

---

## The solution

![Capability seam](images/capability-seam.en.svg)

| Role | This lesson |
|---|---|
| **Definition** | `ctx.shell.run(command)` |
| **Provider** | `LocalShell` / `SandboxShell` |
| **Consumer** | `tool_bash` — never imports a concrete runner |

Teaching `SandboxMode`: `read-only` / `workspace-write` / `danger-full-access`. Not bwrap. Swap providers; **the bash tool code does not change**.

```
/local      LocalShell
/sandbox    SandboxShell workspace-write
/readonly   SandboxShell read-only
```

Under sandbox, `echo hi > /tmp/dsh-outside.txt` is denied. Under local, this layer will not stop an absolute path.

---

## What changed from s07

| Piece | Before (s07) | After (s08) |
|---|---|---|
| bash | hardcoded | Provider |
| Swap world | edit the tool | swap a plugin |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s08_capability_seam/code.py
pytest tests/test_invariants.py -k sandbox
```

---

## vs official DSH

A seam is Definition + ≥1 Provider + ≥1 Consumer. Host vs sandbox are two providers of the same definition.

---

## What's next

The sandbox fences paths, not human consent.

→ [s09 Approval](../s09_approval/)

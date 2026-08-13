# s03: Tool Registry — Adding a tool is a registration

[English](README.en.md) · [中文](README.md)

s01 → [s02](../s02_session_log/) → `s03` → [s04](../s04_turn_step/) → … → [s_full](../s_full/)

> *Adding a tool is a registration, not a loop edit*
>
> **Harness layer**: the tool table — what the model can actually touch.

---

## The problem

With only bash, read means `cat`, write means `echo ... >`, edit means `sed`. The model thinks "read this file" but has to spell shell. Tokens burn; paths escape into your home directory.

---

## The solution

![Tool registry](images/tool-registry.en.svg)

The s01 loop is intact. The only change: `tools.execute(name, arguments)` instead of a hardcoded `run_bash()`.

Adding a tool is two things:

1. **Define** a JSON schema (what the model can do)
2. **Register** a handler — `register()` returns a **disposer** so the schema vanishes on unload

Every file path goes through `safe_path()` and must stay inside `./workspace`. Bash can still use absolute paths; s08's sandbox provider is what fences that.

Four tools: `bash`, `read_file`, `write_file`, `edit_file`. `edit_file` replaces the **first** `old_text` only.

---

## What changed from s02

| Piece | Before (s02) | After (s03) |
|---|---|---|
| Tools | 1 (bash) | 4 |
| Dispatch | hardcoded bash | `ToolRegistry` |
| Paths | none | `safe_path()` |
| Unload | none | disposer |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s03_tool_registry/code.py
```

1. `Create hello.txt containing hello world, then read it back.`
2. `Edit hello.txt: replace hello with hi.`

---

## vs official DSH

Official `ctx.tools.register` returns a disposer. This lesson is homework for s06's reversible effects.

---

## What's next

"Work still owed" is still implicit: the while spins again.

→ [s04 Turn / Step](../s04_turn_step/)

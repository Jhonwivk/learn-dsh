# s06: Mini Cordis — Everything is a plugin

[English](README.en.md) · [中文](README.md)

s04 → [s05](../s05_prompt_assembly/) → `s06` → [s07](../s07_waterfall/) → … → [s_full](../s_full/)

> *Everything is a plugin*
>
> **Harness layer**: reversible registration — unloading a component withdraws its side effects.

---

## The problem

s05 can reassemble the prefix, but which tools are mounted is still hardcoded at boot. Products need to hot-unload the filesystem, swap persona, keep bash-only in tests. If unload means editing the loop, the extension point hid in the `while` again.

Cordis is not "another plugin table". **Registration is an effect**: you get a disposer; unload runs them in reverse.

---

## The solution

![Mini Cordis](images/mini-cordis.en.svg)

`Context` holds `tools` and `prompt`. A plugin's `apply(ctx)` only hangs things on those services, via `ctx.effect(disposer)`.

The loop only sees `ctx.tools` / `ctx.prompt`. REPL `/unload-fs` disposes and reboots without `fs_plugin`. The next step, `write_file` is gone from the schema.

---

## What changed from s05

| Piece | Before (s05) | After (s06) |
|---|---|---|
| Assembly | handwritten registry | `boot(*plugins)` |
| Lifecycle | process-global | `ctx.dispose()` |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s06_mini_cordis/code.py
```

Write a file, `/unload-fs`, ask to write another.

```sh
pytest tests/test_invariants.py -k cordis
```

---

## vs official DSH

Official "everything is a plugin" **includes the agent loop**. The teaching version does not (so we can keep "don't edit while"). Tools and prompt sections are reversible effects. Backbone fidelity, not 219-package fidelity.

---

## What's next

Policy like "deny `rm -rf`" must not become an `if` inside execute.

→ [s07 Waterfall](../s07_waterfall/)

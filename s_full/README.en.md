# s_full: Capstone — many mechanisms, one loop

[English](README.en.md) · [中文](README.md)

s01 → … → [s12](../s12_preset/) → `s_full`

> *Many mechanisms, one loop*
>
> **Harness layer**: s01–s12 in one runnable system; `--ptc` turns on Code Mode.

---

## The problem

Each of the first 12 lessons adds one layer. A real agent does not run with one layer. The hard part is seeing **where** each mechanism hangs on the loop — not stacking features.

---

## The solution

![System](images/system.en.svg)

`s_full` does not invent a new loop. It `boot_preset(...)`, then optionally mounts `ptc_plugin`.

```text
user input
  → pre_step waterfall (pass-through here)
  → user/message into the log
  → each step:
        flush skill injects
        assemble prompt + live tool names
        derive_messages(log)
        model
        no tool_calls → end turn
        else tools.execute
              pre_execute (deny_rm / fail-closed / approval)
              handler (bash uses ctx.shell)
              post_execute
        tool/result into the log
```

### `--ptc`: Code Mode

`run_code` executes a short Python program. Helpers `bash` / `read_file` / `write_file` / `edit_file` / `load_skill` call the **same** `ctx.tools.execute`. Sandbox, approval, and `rm -rf` denial still apply. Not a second loop — one program scheduling many tools.

```sh
python s_full/code.py --preset standard --approval allow --ptc
```

`--help` does not need an API key.

---

## What code.py contains

| Lesson | Where it hangs |
|---|---|
| s02 log | `derive_messages` |
| s04 turn/step | control events |
| s05–s06 | assemble / reversible effects |
| s07 waterfall | pre/post execute |
| s08 seam | `ctx.shell` |
| s09 approval | fail-closed + ask/allow |
| s10 skills | inject |
| s11 subagent | child log |
| s12 preset | yaml |
| this chapter | optional `run_code` |

---

## Try it

```sh
python s_full/code.py --preset minimal
python s_full/code.py --ptc --approval allow
pytest tests/test_invariants.py tests/test_chapters_boot.py
```

Watch whether `run_code` writing to `/tmp/...` is still sandbox-denied.

---

## End and beginning

From s01 to s_full the surface grew; the core did not:

```python
while True:
    messages = derive_messages(log, system)
    response = LLM(messages, tools)
    if not response.tool_calls:
        return
```

DeepSeek Harness complexity is harness complexity, not another agent brain.

For production:

```sh
npx @deepseek-ai/dsh web
```

This repo is an unofficial teaching nano-harness.

# s12: Preset — A preset is a yaml file, not a new loop

[English](README.en.md) · [中文](README.md)

s10 → [s11](../s11_subagent/) → `s12` → [s_full](../s_full/)

> *A preset is a yaml file, not a new loop*
>
> **Harness layer**: the same `agent_loop`, different plugin lists.

---

## The problem

If "minimal mode" and "standard mode" are two `while True`s, every later mechanism is patched twice. Official DSH uses yaml presets to select tool rows.

| File | What it mounts |
|---|---|
| `presets/minimal.yaml` | persona + sandbox bash |
| `presets/standard.yaml` | plus fs, deny_rm, approval, skills, subagent |

---

## The solution

![Preset](images/preset.en.svg)

Switching presets is `ctx.dispose()` then `boot_preset(name)`. No second `while`.

```
/preset minimal     # write_file disappears
/preset standard
```

Yaml names map to Python plugin functions. Production presets also describe the model, permission packs, and bundles. This lesson only keeps "composition is data".

---

## What changed from s11

| Piece | Before (s11) | After (s12) |
|---|---|---|
| Assembly | hardcoded `boot_*` | yaml list |
| Swap set | edit Python | swap a file |
| Loop | unchanged | unchanged |

---

## Try it

```sh
python s12_preset/code.py
pytest tests/test_invariants.py -k preset
```

Capstone: [s_full](../s_full/); `--ptc` turns on `run_code`.

---

## vs official DSH

An agent preset is yaml. PTC is also a preset, not another loop. This course keeps PTC behind `s_full --ptc`.

---

## What's next

→ [s_full](../s_full/): many mechanisms, one loop.

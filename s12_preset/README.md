# s12: Preset — Preset 是一份 yaml，不是新循环

[English](README.en.md) · [中文](README.md)

s10 → [s11](../s11_subagent/) → `s12` → [s_full](../s_full/)

> *「Preset 是一份 yaml，不是新循环」*
>
> **Harness 层**：同一 `agent_loop`，不同 plugin 列表。

---

## 问题

「极简模式」和「标准模式」如果是两份 `while True`，以后每一层机制都要改两遍。官方 DSH 用 yaml preset 选择工具行（standard / PTC / minimal / cordis）。教学仓两份：

| 文件 | 装什么 |
|---|---|
| `presets/minimal.yaml` | persona + sandbox bash |
| `presets/standard.yaml` | 再加上 fs、deny_rm、审批、skills、subagent |

---

## 解决方案

![Preset](images/preset.svg)

```yaml
name: minimal
sandbox: workspace-write
approval: allow
plugins:
  - persona
  - sandbox
  - bash
```

换 preset 是 `ctx.dispose()` 再 `boot_preset(name)`。没有第二个 while。

```
/preset minimal     # 模型不再看到 write_file
/preset standard
```

yaml 里的名字映射到 Python plugin 函数。这是教学用的「工具行」；生产 preset 还描述模型、权限包、bundle。本课只保真「组合是数据，不是新循环」。

---

## 相对 s11 多了什么

| 组件 | 之前 (s11) | 之后 (s12) |
|---|---|---|
| 组装 | 代码里写死 boot_* | yaml 列表 |
| 切换能力集 | 改 Python | 换文件 |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s12_preset/code.py
pytest tests/test_invariants.py -k preset
```

`/preset minimal` 后请模型写文件 — 不应再有 `write_file`。

合订本：[s_full](../s_full/)；`--ptc` 打开 Code Mode 的 `run_code`。

---

## 对照官方 DSH

官方 agent preset 是一份 yaml，同一进程可跑不同能力集。PTC 也是 preset，不是另一种 loop。教学把 PTC 留到 `s_full --ptc`，避免主线过重。

---

## 下一课

→ [s_full](../s_full/)：机制很多，循环一个。

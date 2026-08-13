# s03: Tool Registry — 加工具 = 注册，不是改 loop

[English](README.en.md) · [中文](README.md)

s01 → [s02](../s02_session_log/) → `s03` → [s04](../s04_turn_step/) → … → [s_full](../s_full/)

> *「加工具 = 注册，不是改 loop」*
>
> **Harness 层**：工具表 — 模型能伸手碰到的东西。

---

## 问题

只有 bash 时，读文件靠 `cat`，写文件靠 `echo ... >`，改文件靠 `sed`。模型心里想的是「读这个文件」，嘴上却要拼出 shell。浪费 token，还容易截断、转义、把路径写到家目录。

---

## 解决方案

![工具注册表](images/tool-registry.svg)

s01 的循环完整保留（derive → 模型 → 写回 → 执行）。唯一的变化是：不再写死 `run_bash()`，而是 `tools.execute(name, arguments)`。

加工具只做两件事：

1. **定义**：schema（给模型看「我能干什么」）
2. **注册 handler**：`register()` 返回 **disposer** — 卸载时 schema 从下一请求消失

```python
dispose = tools.register("read_file", "...", schema, handler)
output = tools.execute(name, arguments)
dispose()   # 下一轮 openai_tools() 里不再出现
```

路径一律 `safe_path()`：解析后必须落在 `./workspace` 内，否则 `PermissionError`。这是文件工具的围栏；bash 仍能用绝对路径（s08 的 sandbox Provider 才挡）。

本课四件工具：`bash` / `read_file` / `write_file` / `edit_file`。`edit_file` 只替换**第一处** `old_text`，避免一次改崩整个文件。

---

## 相对 s02 多了什么

| 组件 | 之前 (s02) | 之后 (s03) |
|---|---|---|
| Tools | 1（bash） | 4（bash, read, write, edit） |
| 分发 | 写死 bash | `ToolRegistry` |
| 路径 | 无 | `safe_path()` |
| 卸载 | 无 | `register()` 返回 disposer |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s03_tool_registry/code.py
```

1. `Create hello.txt containing hello world, then read it back.`
2. `Edit hello.txt: replace hello with hi.`
3. 观察模型是调用 `write_file` 还是退回 `bash` + `echo`。

不联网：`pytest tests/test_invariants.py -k tool_registry`

---

## 对照官方 DSH

官方 `ctx.tools.register` 返回 disposer；插件卸载后工具从 schema 消失。教学版把这件事提前到 s03，作为 s06 可逆 effect 的预习。

---

## 下一课

循环里「还欠工作」仍是隐式的：while 再转一圈。官方把这做成日志结构。

→ [s04 Turn / Step](../s04_turn_step/)

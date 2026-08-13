# s05: Prompt Assembly — 每步重装前缀

[English](README.en.md) · [中文](README.md)

s03 → [s04](../s04_turn_step/) → `s05` → [s06](../s06_mini_cordis/) → … → [s_full](../s_full/)

> *「每步重装前缀」*
>
> **Harness 层**：系统提示是注册上去的段落，不是写死的字符串。

---

## 问题

s04 的 system 是常量。工具被 disposer 摘掉以后，OpenAI 的 `tools=` 已经变了，但模型可能还在一段过期的「你可以使用 write_file」文字里。人格、cwd、技能目录、权限说明都会随插件增减 — 如果只在启动时拼一次，前缀会撒谎。

---

## 解决方案

![Prompt 组装](images/prompt-assembly.svg)

`SystemPrompt` 收集具名 section。每个 **step** 调用一次 `assemble(tools)`：先跑各 section 的 render，再追加当前工具名列表。

```python
prompt.register("persona", lambda: "You are a coding agent...")
prompt.register("cwd", lambda: f"Your working directory is {WORKSPACE}.")
system = prompt.assemble(tools)   # 每 step 一次
messages = derive_messages(log, system)
```

循环仍然不知道有哪些 section。这是后面 plugin 能改人格、而不改 loop 的原因。

注意：system 文本**不是**会话日志的一部分。它每步重算。日志仍是 user / assistant / tool 的真源；前缀是「此刻的世界描述」。

---

## 相对 s04 多了什么

| 组件 | 之前 (s04) | 之后 (s05) |
|---|---|---|
| System | 常量字符串 | `SystemPrompt` sections |
| 工具列表 | 只在 OpenAI `tools=` | 同时写进前缀 |
| 组装时机 | 启动一次 | 每个 step |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s05_prompt_assembly/code.py
```

问模型「你现在有哪些工具？」应能同时对上 schema 和前缀里的名字。

Stage 1 结束。下一阶段开始 **不改 loop 的扩展**。

---

## 对照官方 DSH

官方 `ctx.systemPrompt` 每一步收集插件注册的 section 和当前工具 schema。教学版用一个很小的 `register(name, render)` 模拟同一时机。

---

## 下一课

工具和 section 现在是「进程级全局」。要卸掉文件系统插件，得有可逆的注册。

→ [s06 迷你 Cordis](../s06_mini_cordis/)

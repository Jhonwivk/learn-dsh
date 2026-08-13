# s11: Subagent — 子 agent 独立日志，scope 不继承

[English](README.en.md) · [中文](README.md)

s09 → [s10](../s10_skills/) → `s11` → [s12](../s12_preset/) → [s_full](../s_full/)

> *「子 agent 独立日志，scope 不继承」*
>
> **Harness 层**：父子只用 lineage 数据连接。

---

## 问题

「去列出文件并总结」如果跑在父会话里，子步骤的工具噪声会污染父上下文。复制 `messages[]` 切片看起来省事，但父后来的 inject、压缩、审批状态都会意外漏下去 — 这就是「scope 继承」的坑。

官方：子会话是**新的日志**。父子之间只有 lineage（谁生了谁、任务是什么、摘要是什么），不是共享作用域。

---

## 解决方案

![子 agent lineage](images/subagent-lineage.svg)

子会话是一个 **新的 `log = []`**。子 agent 用同一套 plugin 开机（所以有工具），但看不到父会话里的 `user/message`。父日志只追加：

- `subagent/start` — `child_id`、任务
- `subagent/end` — 摘要、子事件数量

`derive_messages(child_log)` 投影不出父任务原文。循环还是 s10 的 `agent_loop`。`spawn_subagent` 是一个普通工具。

子 context **不注册** `spawn_subagent`，避免教学里套娃。审批对子会话用 `allow`，免得卡在无人值守的 y/N。

```
/spawn List files in the workspace and return names only.
```

---

## 相对 s10 多了什么

| 组件 | 之前 (s10) | 之后 (s11) |
|---|---|---|
| 会话 | 一条 log | 父 log + 子 log |
| 连接 | 无 | lineage 事件 |
| 工具 | 无 spawn | `spawn_subagent` |
| Loop | 不变 | 子循环复用同一函数 |

---

## 试一下

```sh
python s11_subagent/code.py
```

让父 agent 委派一个只读任务。父日志应出现 `subagent/start` 和 `subagent/end`；子过程的中间 `tool/result` 不应出现在父的 `derive_messages` 里。

```sh
pytest tests/test_invariants.py -k subagent
```

---

## 对照官方 DSH

官方 `ctx.subagents`：子 agent 独立 session，scope 不继承。教学版不实现并发队、取消和预算，只把「两条 log + lineage」跑通。

---

## 下一课

standard 和 minimal 不该是两份 Python 循环。

→ [s12 Preset](../s12_preset/)：一份 yaml，不是新循环。

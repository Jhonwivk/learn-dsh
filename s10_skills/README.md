# s10: Skills — 知识按需写入日志

[English](README.en.md) · [中文](README.md)

s08 → [s09](../s09_approval/) → `s10` → [s11](../s11_subagent/) → [s12](../s12_preset/) → [s_full](../s_full/)

> *「知识按需写入日志」*
>
> **Harness 层**：skill 是文件；加载 = `user/message` `source=inject`。

---

## 问题

把「怎么写 demo greeting」塞进 system prompt，每个 step 都付钱，而且和「模型这一轮到底看没看见」脱节。DSH 的 `agent.inject` 不维护第二份 system 字符串：加载知识 = 往**会话日志**追加一条模型可见的用户消息。

---

## 解决方案

![Skills 注入](images/skills-inject.svg)

```python
ctx.pending_injects.append("[injected skill: demo-skill]\n" + body)
# 下一步 step/start 之后、模型请求之前：
append(log, "user/message", content=..., source="inject")
```

工具 `load_skill` 只负责入队。循环在 `step/start` 之后 `flush_injects`。while 条件没变。

磁盘布局：

```
skills/demo-skill/SKILL.md
```

和 Claude Code / DSH 一样：目录名是 skill 名，入口文件叫 `SKILL.md`。

REPL 也可 `/skill demo-skill` 先入队，再发一句用户消息打开 turn。

---

## 相对 s09 多了什么

| 组件 | 之前 (s09) | 之后 (s10) |
|---|---|---|
| 知识 | 只有 prompt sections | `skills/<name>/SKILL.md` |
| 加载 | 无 | inject 进日志 |
| 真源 | 仍是 log | inject 也是 log 事件 |
| Loop | 不变 | 多一次 flush 队列 |

---

## 试一下

```sh
python s10_skills/code.py
```

`Load the demo-skill and follow it.` 或 `/skill demo-skill` 后再下指令。工作区应出现 `hello-from-skill.txt`，内容为 `hello from injected skill`。

```sh
pytest tests/test_invariants.py -k skill
```

---

## 对照官方 DSH

官方 skill 加载结果进入 session log（inject），不是偷偷改 system。教学版用 `source=inject` 的 `user/message` 表达同一不变量：模型可见即已记录。

---

## 下一课

把长任务丢给「另一个大脑」时，如果共享同一条 log，子任务会看见父会话的全部八卦。

→ [s11 子 agent](../s11_subagent/)：独立日志，scope 不继承。

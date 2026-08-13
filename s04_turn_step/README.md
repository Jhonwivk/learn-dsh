# s04: Turn / Step — 一轮多步，步是一次模型请求

[English](README.en.md) · [中文](README.md)

s02 → [s03](../s03_tool_registry/) → `s04` → [s05](../s05_prompt_assembly/) → … → [s_full](../s_full/)

> *「一轮多步，步是一次模型请求」*
>
> **Harness 层**：把「还欠工作」写成日志结构，而不是 while 里的隐式状态。

---

## 问题

用户说一句话，模型可能先 `read_file`，再 `edit_file`，再开口总结。那是几次「模型请求」？几次「用户回合」？

如果日志里只有 user / assistant / tool，回放和 UI 分不清「同一句话里的第二步」和「用户又说了一句」。计费、限流、压缩策略也需要对齐官方名词。

---

## 解决方案

![Turn 和 Step](images/turn-step.svg)

官方定义（教学版原样采用）：

- **步骤（step）** = **一次**模型请求 + 它调用的工具
- **轮次（turn）** = 零个或多个步骤：领到输入时打开，不再欠工作时关闭

工具跑完若还需要模型看结果，就在**同一 turn** 里开下一 step。模型不再 `tool_calls`，turn 以 `natural_stop` 结束。

日志多了 `turn/start|end`、`step/start|end`。`derive_messages` 仍然只投影 user / assistant / tool — 控制事件给回放和 UI，不塞进模型。

```python
append(log, "turn/start", turn=turn)
append(log, "user/message", ...)
while True:
    append(log, "step/start", turn=turn, step=step)
    # derive → model → tools
    append(log, "step/end", ...)
    if not tool_calls:
        append(log, "turn/end", reason="natural_stop")
        return
```

循环体还是 derive → model → tools。只是日志长了结构。

---

## 相对 s03 多了什么

| 组件 | 之前 (s03) | 之后 (s04) |
|---|---|---|
| 轮次 | 隐式（一次用户输入） | `turn/start` … `turn/end` |
| 步骤 | 隐式（while 一圈） | `step/start` … `step/end` |
| 还欠工作 | while 继续 | 同 turn 下一 step |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s04_turn_step/code.py
```

给一个需要多次工具的任务，例如：「写 `a.txt` 为 foo，再读回来确认。」看同一个 turn 里 `step` 是否增加。

---

## 对照官方 DSH

官方轮次流程：claim 输入 → 开 turn → 只要还欠工作就开 step → 模型 + 工具 → 不再欠则 `natural_stop`。教学版不实现 claim 队列和抢占，只把生命周期写进日志。

---

## 下一课

System 还是常量字符串。工具被摘掉以后，模型仍可能在前缀里看到过期的能力清单。

→ [s05 Prompt 组装](../s05_prompt_assembly/)：每步重装前缀。

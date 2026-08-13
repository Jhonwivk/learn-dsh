# s02: Session Log — 模型可见即已记录

[English](README.en.md) · [中文](README.md)

[s00](../s00_architecture_overview/) → [s01](../s01_agent_loop/) → `s02` → [s03](../s03_tool_registry/) → … → [s_full](../s_full/)

> *「模型可见即已记录」*
>
> **Harness 层**：仅追加会话日志 — DSH 的唯一真源。

---

## 问题

s01 把状态放在 `messages[]` 里。对 OpenAI SDK 很方便，但只要你做这四件事，就会立刻分叉出第二份真相：

- **回放**：UI 要按事件渲染，不能只拿 Chat Completions 数组
- **Fork / 子 agent**：复制 messages 还是复制「发生过什么」？
- **压缩**：摘要写进 messages 之后，原始工具输出还在不在？
- **Inject**：skill、系统通知从哪插入，才算「模型看见了」？

DSH 的选择：不要维护第二份 `messages` 真源。

---

## 解决方案

![会话日志](images/session-log.svg)

仅追加的 `log` 是唯一存储。模型历史用 `derive_messages(log)` **投影**出来。送进模型的每一条都必须能从日志重建。运行时 `assert_model_visible_is_logged` 卡住这件事。

```python
append(log, "user/message", content=query)
while True:
    messages = derive_messages(log)
    assert_model_visible_is_logged(log, messages)
    response = client.chat.completions.create(messages=messages, tools=...)
    append(log, "assistant/message", ...)
    if not tool_calls:
        return
    append(log, "tool/call", ...)
    append(log, "tool/result", ...)
```

`while` 没变。变的是状态住在哪。

---

## 本课事件种类

| kind | 谁写 | 是否进入 derive |
|---|---|---|
| `user/message` | 人类（以及后面的 inject） | 是，`role=user` |
| `assistant/message` | 一次模型回复，含 `tool_calls` | 是 |
| `tool/call` | 执行前 | 否（给 UI / 回放） |
| `tool/result` | 执行后 | 是，`role=tool` |

控制事件（从 s04 起的 turn/step）同样不进模型。这是「模型可见」和「系统可见」的分界。

---

## 相对 s01 多了什么

| 组件 | 之前 (s01) | 之后 (s02) |
|---|---|---|
| 真源 | `messages[]` | 仅追加 `log` |
| 模型输入 | 直接用列表 | `derive_messages(log)` |
| 不变量 | 无 | 投影必须等于送出的非 system 消息 |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s02_session_log/code.py
```

跑完一轮后看终端打印的 `log events` 数量。不联网检查：

```sh
pytest tests/test_invariants.py -k session_log
```

---

## 对照官方 DSH

官方 `ctx.sessions`：会话是仅追加 `SessionEvent[]`；`deriveMessages()` 是投影，不是存储。`agent.inject` 往日志里写 `user/message`，而不是改 system 字符串。本课是那条规则的最小可运行版。

---

## 下一课

只有 bash 时，读文件靠 `cat`，截断和转义都会咬人。

→ [s03 工具注册表](../s03_tool_registry/)：加工具 = 注册，不是改 loop。

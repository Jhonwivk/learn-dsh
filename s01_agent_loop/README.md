# s01: The Agent Loop — One loop and Bash is all you need

[English](README.en.md) · [中文](README.md)

[s00](../s00_architecture_overview/) → `s01` → [s02](../s02_session_log/) → s03 → … → [s_full](../s_full/)

> *「One loop and Bash is all you need」* — 一个工具 + 一个循环 = agent。
>
> **Harness 层**：循环 — 模型第一次接到真实世界。

---

## 问题

你对模型说：「列出工作区文件，然后跑一下 hello.py。」

模型可以**写出**一条 bash 命令，但写完就停了：它不会自己执行，也不会根据执行结果继续推理。

你可以手工跑命令、把输出贴回对话、再等下一条。每一轮你都是中间层。把这个往返自动化，就是本课。

DeepSeek 的 OpenAI 兼容接口没有 Anthropic 的 `stop_reason == "tool_use"`。判断标准是：`message.tool_calls` 是否为空。语义相同：模型举手要工具 → 继续；模型说做完了 → 退出。

---

## 解决方案

![Agent Loop](images/agent-loop.svg)

一个 `while True`：有 `tool_calls` 就执行并写回，没有就结束。整段流程只靠这一个信号：

| 信号 | 含义 | 循环动作 |
|---|---|---|
| `message.tool_calls` 非空 | 模型举手：「我需要工具」 | 执行 → 把 `role=tool` 写回 → 继续 |
| `message.tool_calls` 为空 | 模型说：「做完了」 | 退出循环 |

---

## 怎么工作

**第 1 步**：用户问题进 `messages`（本课还带一条 system，告诉模型 cwd 是 workspace）。

```python
messages = [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": query},
]
```

**第 2 步**：调用 DeepSeek，带上唯一的工具 `bash`。

```python
response = client.chat.completions.create(
    model=MODEL, messages=messages, tools=[BASH_TOOL],
)
```

**第 3 步**：把 assistant 消息追加进去。没有 tool_calls → 返回文本。

```python
messages.append({... assistant ...})
if not message.tool_calls:
    return message.content
```

**第 4 步**：执行 bash（`cwd=./workspace`，超时 30s），把 stdout/stderr 作为 `role=tool` 写回，回到第 2 步。

```python
for call in message.tool_calls:
    output = run_bash(...)
    messages.append({"role": "tool", "tool_call_id": call.id, "content": output})
```

拼起来不到 40 行。这不是智能本身，而是让模型能**持续行动**的最小运行时。模型决定（要不要调工具、调哪条命令）；harness 执行（跑命令、把结果变成下一条消息）。后面每一课都叠在这段 `while` 上 — **循环本身不再改**。

本课 bash 的 cwd 是仓库根下的 `./workspace`，避免教学 agent 扫家目录。这是围栏的最小版本；真正的能力缝在 s08。

---

## 速查

| 概念 | 一句话 |
|---|---|
| Agent loop | `while True` + 「还有没有 tool_calls」 |
| 工具 | 本课只有 `bash` |
| 退出 | `not message.tool_calls`（不是 Anthropic 的 `stop_reason`） |
| 工作区 | `./workspace` |

---

## 相对 s00 多了什么

| 组件 | 之前 | 之后 |
|---|---|---|
| Agent loop | 无 | `while` + `tool_calls` |
| Tools | 无 | `bash` |
| Messages | 无 | 累加列表 |
| 退出 | 无 | `not message.tool_calls` |

---

## 试一下

> **安全**：模型生成的命令会真的执行。默认 cwd 是 `workspace/`。s08 才会把「工作区外绝对路径」挡掉。

```sh
cd learn-dsh
python s01_agent_loop/code.py
```

需要 `DEEPSEEK_API_KEY`。可以试：

1. `List files in the workspace.`
2. `Create hello.txt containing hello world, then show it with cat.`
3. `What is the current date?`

观察：模型何时调用工具（循环继续），何时不再调用（循环结束）？同一轮用户输入里，工具会不会被调用多次？

---

## 对照官方 DSH

官方极简模式是「持久 bash + 编辑器」。本课比那更小：故意只有 bash，好让你先看见循环。生产里 loop 本身也是插件（`dsh-agent-loop` 可整颗替换）；教学版把 loop 写死成函数，是为了对照「后面绝不改这段 while」。

---

## 下一课

状态现在住在 `messages[]` 里。fork、回放、UI、压缩都会立刻分叉出第二份真相。

→ [s02 会话日志](../s02_session_log/)：扔掉第二份 `messages` 真源。模型可见即已记录。

# s01: The Agent Loop — One loop and Bash is all you need

[English](README.en.md) · [中文](README.md)

[s00](../s00_architecture_overview/) → `s01` → [s02](../s02_session_log/) → s03 → … → [s_full](../s_full/)

> *One loop and Bash is all you need* — one tool + one loop = an agent.
>
> **Harness layer**: the loop — the model's first contact with the real world.

---

## The problem

You ask the model: "List the files in the workspace and run hello.py."

The model can **write** a bash command, then it stops. It will not execute the command, and it will not keep reasoning from the result.

You could run it yourself, paste the output back, wait for the next command. Every round-trip, you are the middle layer. Automating that round-trip is this chapter.

DeepSeek's OpenAI-compatible API has no Anthropic `stop_reason == "tool_use"`. The signal is whether `message.tool_calls` is empty. Same meaning: the model raises its hand for a tool → continue; the model says it is done → exit.

---

## The solution

![Agent Loop](images/agent-loop.en.svg)

A `while True`: if there are `tool_calls`, execute and append; if not, stop. The whole flow hinges on one signal:

| Signal | Meaning | Loop action |
|---|---|---|
| `message.tool_calls` present | Model raises a hand: "I need a tool" | Execute → append `role=tool` → continue |
| `message.tool_calls` empty | Model says: "I'm done" | Exit the loop |

---

## How it works

**Step 1.** Put the user question into `messages` (this lesson also sends a system line: cwd is workspace).

```python
messages = [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": query},
]
```

**Step 2.** Call DeepSeek with the only tool, `bash`.

```python
response = client.chat.completions.create(
    model=MODEL, messages=messages, tools=[BASH_TOOL],
)
```

**Step 3.** Append the assistant message. No tool_calls → return text.

**Step 4.** Run bash (`cwd=./workspace`, 30s timeout), append stdout/stderr as `role=tool`, go back to step 2.

Under 40 lines. This is not intelligence. It is the smallest runtime that lets the model **keep acting**. The model decides; the harness executes. Every later chapter stacks on this `while` — **the loop itself does not change**.

Bash cwd is `./workspace` so the teaching agent does not scan your home directory. That is the smallest fence; the real capability seam is s08.

---

## Quick reference

| Idea | One-liner |
|---|---|
| Agent loop | `while True` + "are there tool_calls?" |
| Tools | `bash` only |
| Exit | `not message.tool_calls` (not Anthropic `stop_reason`) |
| Workspace | `./workspace` |

---

## What changed from s00

| Piece | Before | After |
|---|---|---|
| Agent loop | none | `while` + `tool_calls` |
| Tools | none | `bash` |
| Messages | none | accumulating list |
| Exit | none | `not message.tool_calls` |

---

## Try it

```sh
cd learn-dsh
python s01_agent_loop/code.py
```

Needs `DEEPSEEK_API_KEY`. Try:

1. `List files in the workspace.`
2. `Create hello.txt containing hello world, then show it with cat.`
3. `What is the current date?`

Watch: when does the model call a tool (loop continues), and when does it stop?

---

## vs official DSH

Official minimal mode is persistent bash + editor. This lesson is smaller on purpose: bash only, so you can see the loop. In production the loop itself is a plugin (`dsh-agent-loop` is swappable). The teaching version freezes the loop as a function so later chapters can refuse to edit it.

---

## What's next

State lives in `messages[]`. Fork, replay, UI, and compaction immediately grow a second truth.

→ [s02 Session Log](../s02_session_log/): throw away the second source of truth.

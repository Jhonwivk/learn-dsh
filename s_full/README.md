# s_full: 合订本 — 机制很多，循环一个

[English](README.en.md) · [中文](README.md)

s01 → … → [s12](../s12_preset/) → `s_full`

> *「机制很多，循环一个」*
>
> **Harness 层**：把 s01–s12 挂回同一个可运行系统；`--ptc` 才打开 Code Mode。

---

## 问题

前 12 课每课只加一层，适合学习。真实 agent 不会只带一层跑。难点不是把功能堆起来，而是看清它们都挂在循环的**哪个位置**。

---

## 解决方案

![系统](images/system.svg)

`s_full` 不发明新循环。它 `boot_preset(...)`，可选再挂 `ptc_plugin`。

```text
用户输入
  → pre_step waterfall（本课默认放行）
  → user/message 写入 log
  → 每个 step：
        flush 队列里的 skill inject
        assemble prompt sections + 当前工具名
        derive_messages(log)
        模型
        若无 tool_calls → turn 结束
        否则 tools.execute
              pre_execute（deny_rm / fail-closed / approval）
              handler（bash 走 ctx.shell Provider）
              post_execute
        tool/result 写回 log
```

### `--ptc`：Code Mode

`run_code` 跑一小段 Python。助手函数 `bash` / `read_file` / `write_file` / `edit_file` / `load_skill` **调用同一条** `ctx.tools.execute`。所以 sandbox、审批、`rm -rf` 拒绝仍然生效。它不是第二个 loop，是一次程序调度多次工具。

```sh
python s_full/code.py --preset standard --approval allow --ptc
```

`--help` 不需要 API key。

---

## code.py 包含什么

| 来源课 | 挂在哪 |
|---|---|
| s02 日志 | `derive_messages` |
| s04 turn/step | 控制事件 |
| s05–s06 prompt / effect | 每步组装、可逆注册 |
| s07 waterfall | pre/post execute |
| s08 seam | `ctx.shell` |
| s09 审批 | fail-closed + ask/allow |
| s10 skills | inject |
| s11 subagent | 独立子 log |
| s12 preset | yaml |
| 本课 | 可选 `run_code` |

---

## 试一下

```sh
python s_full/code.py --preset minimal
python s_full/code.py --ptc --approval allow
pytest tests/test_invariants.py tests/test_chapters_boot.py
```

可以试：

1. `List files in the workspace.`
2. `Load demo-skill and follow it.`（standard preset）
3. 打开 `--ptc` 后：`Write ptc-hello.txt using run_code, then read it back.`

观察：`run_code` 里写 `/tmp/...` 是否仍被 sandbox deny。

---

## 结束亦是开始

从 s01 到 s_full，代码表面变长，核心没变：

```python
while True:
    messages = derive_messages(log, system)
    response = LLM(messages, tools)
    if not response.tool_calls:
        return
    # execute → append tool/result
```

DeepSeek Harness 的复杂性不是「另一个 agent 大脑」，而是一个成熟 harness 的复杂性。模型负责判断；harness 负责把环境、工具、权限、知识和组合方式组织好。

生产请用：

```sh
npx @deepseek-ai/dsh web
```

本仓库是教学 nano-harness，非官方、非附属。

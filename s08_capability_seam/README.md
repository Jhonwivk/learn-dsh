# s08: Capability Seam — 缝是三角色，换 Provider 即换世界

[English](README.en.md) · [中文](README.md)

s06 → [s07](../s07_waterfall/) → `s08` → [s09](../s09_approval/) → … → [s_full](../s_full/)

> *「缝是三角色，换 Provider 即换世界」*
>
> **Harness 层**：Service Definition / Provider / Consumer。

---

## 问题

s07 的 bash 直接 `subprocess` 跑在本机，cwd 虽是 workspace，但 `echo hi > /tmp/x` 仍然能写出去。若把「挡绝对路径」写进 `tool_bash`，以后换 Docker / sandbox / SSH 都要改工具。官方说：那不是 interface，那是**能力缝**，必须三角色齐全。

---

## 解决方案

![能力缝](images/capability-seam.svg)

| 角色 | 本课 |
|---|---|
| **Definition** | `ctx.shell.run(command)` — 服务长什么样 |
| **Provider** | `LocalShell`（不挡绝对路径）/ `SandboxShell`（文件效果策略） |
| **Consumer** | `tool_bash` — 只调用 `ctx.shell`，不 import 具体 runner |

教学版 `SandboxMode`：`read-only` / `workspace-write` / `danger-full-access`。**不是 bwrap**，只模拟文件效果策略。换提供方时 **bash 工具代码一行不改**。

```
/local      LocalShell
/sandbox    SandboxShell workspace-write
/readonly   SandboxShell read-only
```

试：sandbox 下 `echo hi > /tmp/dsh-outside.txt` 应被拒绝；local 下这一层不会挡绝对路径（cwd 仍是 workspace）。

`read-only` 用命令形态启发式拦截 `touch` / `>` / `rm` 等；真正的沙箱用 seccomp/landlock，本课不教。

---

## 相对 s07 多了什么

| 组件 | 之前 (s07) | 之后 (s08) |
|---|---|---|
| bash 实现 | 工具函数里写死 | Provider |
| 换执行世界 | 改工具 | 换 plugin |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s08_capability_seam/code.py
pytest tests/test_invariants.py -k sandbox
```

先 `/sandbox`，让模型往 `/tmp` 写文件；再 `/local` 对比。

---

## 对照官方 DSH

官方 capability seam：Definition + 至少一个 Provider + 至少一个 Consumer。Host 与沙箱是同一 Definition 的两个 Provider。教学版用 Protocol + 两个 Python 类。

---

## 下一课

沙箱挡的是路径，不是「人同不同意写」。

→ [s09 审批](../s09_approval/)：审批是事件，缺席 = deny。

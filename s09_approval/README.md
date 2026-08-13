# s09: Approval — 审批是事件，不是 loop 里的 if

[English](README.en.md) · [中文](README.md)

s07 → [s08](../s08_capability_seam/) → `s09` → [s10](../s10_skills/) → … → [s_full](../s_full/)

> *「审批是事件，不是 loop 里的 if」*
>
> **Harness 层**：`tools/pre-execute` 上的 fail-closed 策略。

---

## 问题

写文件、`rm`、`chmod` 要不要问人？如果在 loop 里写 `if mutating: input()`，每个新策略都要改循环，测试里也无法「卸掉审批提供方」。官方语义更硬：**没有审批提供方时，可变操作默认拒绝**（fail-closed），而不是默默放行。

---

## 解决方案

![审批](images/approval.svg)

两条规则：

1. **缺席 = deny。** 没挂 approval provider 时，`write_file` / `edit_file` 以及「看起来会改世界」的 bash（`touch`、`>`、`rm`…）直接 denied。
2. **Provider 决定怎么问。** `ask` 读一行 y/N；`allow` 相当于 YOLO。

循环仍然只调用 `ctx.tools.execute`。拒绝结果写入 `tool/result`，模型能看到。

```
/ask     默认：每次写操作询问
/allow   自动放行
/absent  卸掉审批提供方 → 写操作全 deny
```

实现上是两条 pre_execute 监听器：`fail_closed_plugin` 检查 `ctx.approval_present`；`approval_plugin` 把它设为 True 并决定 ask/allow。都不碰 while。

---

## 相对 s08 多了什么

| 组件 | 之前 (s08) | 之后 (s09) |
|---|---|---|
| 写操作 | sandbox 挡工作区外 | 再加人类审批 |
| 缺席语义 | 无 | fail-closed |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s09_approval/code.py
```

`/absent` 后再请模型写文件，应全部 denied。`/allow` 后同样的写应成功（仍受 sandbox 约束）。

```sh
pytest tests/test_invariants.py -k approval
```

---

## 对照官方 DSH

官方 `ctx.approval` 在 monotonic guards 之前解析 ask。教学版不实现完整的规则引擎，只保留「挂在 pre-execute」和「缺席 = deny」。

---

## 下一课

知识（工作流、仓库惯例）不该塞进永远存在的 system 字符串。

→ [s10 Skills](../s10_skills/)：按需写入日志。

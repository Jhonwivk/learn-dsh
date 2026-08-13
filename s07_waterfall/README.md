# s07: Waterfall — 必须调用 `next()`

[English](README.en.md) · [中文](README.md)

s05 → [s06](../s06_mini_cordis/) → `s07` → [s08](../s08_capability_seam/) → … → [s_full](../s_full/)

> *「Waterfall 必须 `next()`」*
>
> **Harness 层**：环绕中间件 — 策略插入执行管线，不改 while。

---

## 问题

禁止 `rm -rf`、记录审计、截断超长输出……这些都不应该改 loop。如果每个策略都在 `execute()` 里加 `if`，工具函数会变成政策垃圾场，也无法在卸载插件时把政策一起撤掉。

---

## 解决方案

![Waterfall](images/waterfall.svg)

监听器签名是 `(value, next)`。调用 `next()` 把可能被改过的值交给下游；**不调用就短路**。

工具路径：

```
pre_execute waterfall → 真正的 handler → post_execute waterfall
```

本课挂了一个例子：bash 命令里出现 `rm -rf` 时，gate **不调用 next()**，结果写成 `denied by policy`，仍然作为 `tool/result` 写进日志 — 模型看得到拒绝，loop 不知道有政策。

```python
def gate(call, next_fn):
    if call["name"] == "bash" and "rm -rf" in call["arguments"].get("command", ""):
        call["denied"] = "denied by policy: rm -rf is blocked"
        return call  # 不调用 next()
    return next_fn(call)
```

`agent/pre-step` 在 `user/message` 入日志之前跑。本课默认放行；压缩、注入、拒绝整轮会用它。

---

## 相对 s06 多了什么

| 组件 | 之前 (s06) | 之后 (s07) |
|---|---|---|
| 工具执行 | 直接 `handler(**args)` | pre → handler → post |
| 策略 | 无 | `deny_rm_plugin` 短路 |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s07_waterfall/code.py
```

请模型 `rm -rf` 某个目录，应看到 denied。再请它 `echo hello`，应放行。

```sh
pytest tests/test_invariants.py -k waterfall
```

---

## 对照官方 DSH

官方事件是 waterfall：监听器必须 `next()`，不调用即短路。`tools/execute` 被 `pre-execute` / `post-execute` 包住。教学版把同一语义收成一个 `Waterfall` 类。

---

## 下一课

bash 的执行世界（本机 vs 沙箱）如果写在工具函数里，换世界就要改工具。

→ [s08 能力缝](../s08_capability_seam/)：三角色，换 Provider 即换世界。

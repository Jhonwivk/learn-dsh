# s06: Mini Cordis — 一切皆插件

[English](README.en.md) · [中文](README.md)

s04 → [s05](../s05_prompt_assembly/) → `s06` → [s07](../s07_waterfall/) → … → [s_full](../s_full/)

> *「一切皆插件」*
>
> **Harness 层**：可逆注册 — 卸掉组件时副作用撤回。

---

## 问题

s05 已经能每步重装前缀，但「装上哪些工具」还是启动时写死的。产品里你要热卸载文件系统、换一套人格、在测试里只留 bash。如果卸载靠改 loop 或全局 dict.delete，扩展点又藏回了循环。

Cordis 的核心不是「再做一个插件表」，而是 **注册是 effect**：拿到的是 disposer，卸载 = 逆序执行。

---

## 解决方案

![迷你 Cordis](images/mini-cordis.svg)

`Context` 持有 `tools` 和 `prompt`。plugin 的 `apply(ctx)` 只通过这两个服务往上挂东西，并且必须 `ctx.effect(disposer)`。

```python
def fs_plugin(ctx):
    ctx.effect(ctx.tools.register("write_file", ..., handler))

ctx = boot(persona_plugin, bash_plugin, fs_plugin)
ctx.dispose()          # 逆序撤回，工具从 schema 消失
```

循环只看见 `ctx.tools` / `ctx.prompt`。它不知道 fs 是不是还在。

REPL 输入 `/unload-fs`：丢掉整个 ctx 再 `boot(persona, bash)`（教学简化：一次 dispose 卸掉所有 effect；产品里是按插件粒度）。下一 step 模型再也看不到 `write_file`。

---

## 相对 s05 多了什么

| 组件 | 之前 (s05) | 之后 (s06) |
|---|---|---|
| 组装 | 手写 default_registry | `boot(*plugins)` |
| 生命周期 | 进程级全局 | `ctx.dispose()` 可逆 |
| Loop | 不变 | 不变 |

---

## 试一下

```sh
python s06_mini_cordis/code.py
```

先让模型写一个文件，再 `/unload-fs`，再请它写另一个文件 — 应只能改走 bash，或报告没有 write 工具。

```sh
pytest tests/test_invariants.py -k cordis
```

---

## 对照官方 DSH

官方「一切皆插件」，**包括 agent loop 本身**。教学版不把 loop 做成插件（好对照「不改 while」），只把工具和 prompt section 做成可逆 effect。这是保真背骨、不保真 219 包。

---

## 下一课

策略（禁止 `rm -rf`）如果写成 `if name == "bash"` 塞进 execute，loop 又脏了。

→ [s07 Waterfall](../s07_waterfall/)：监听器必须调用 `next()`。

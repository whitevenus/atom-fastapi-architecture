# Cappa 执行流程详解

本文结合你项目里的 `backend/cli.py`，说明从 `main()` 到子命令 `Run.__call__` 的完整执行路径，以及「谁在什么时候调用了 `__call__`」。

---

## 一、入口与顶层流程

你的入口是：

```python
def main() -> None:
    output = cappa.Output(...)
    asyncio.run(cappa.invoke_async(AtomCli, version=__version__, output=output))
```

Cappa 的异步入口 `invoke_async(AtomCli, ...)` 内部会做两件大事：

1. **解析**：根据 `sys.argv` 解析出「选中的命令」和参数，并**实例化**对应的类（如 `AtomCli`、`Run`）。
2. **执行**：根据「选中的命令」解析出一个**可调用对象**（通常是该命令实例的 `__call__`），然后**只调用这一个**。

所以：**不是先调根命令再调子命令**，而是「选了谁就只调谁」。  
当你执行 `atom run --port 8000` 时，被调用的只有 `Run` 的 `__call__`，`AtomCli` 的 `__call__` 不会被执行。

下面用「流程概览 + 代码对应」说明。

---

## 二、流程概览（你执行 `atom run --port 8000` 时）

```
main()
  └─ cappa.invoke_async(AtomCli, ...)
       │
       ├─ 1. parse_command(AtomCli, argv=...)     # 解析命令行
       │      ├─ backend() 解析 argv → 得到「选中的子命令」Run 和参数
       │      └─ command.map_result() 构造「根实例」
       │           → instance = AtomCli(subcmd=Run(host='127.0.0.1', port=8000, ...))
       │      return: command(根), parsed_command(Run 的 Command), instance(根实例), ...
       │
       ├─ 2. resolve_callable(command, parsed_command, instance, ...)
       │      ├─ resolve_implicit_deps(根 command, 根 instance)
       │      │    → {AtomCli: atom_cli实例, Run: run实例}   # 递归子命令填进去
       │      └─ resolve_invoke_handler(parsed_command, implicit_deps)
       │           parsed_command 是 Run 的 Command，没有 .invoke
       │           → 取 implicit_deps[Run] = run实例，返回 run实例.__call__
       │      → resolved = Resolved(callable=run实例.__call__, ...)
       │
       └─ 3. resolved.get_async() 里最终调用 callable()
              → 实际执行 run实例.__call__()
              → Run.__call__(self=run实例)
              → run(host=..., port=8000, ...)  # 你写的业务逻辑
```

要点：

- **parse_command** 返回的 `instance` 始终是「根实例」`AtomCli(subcmd=Run(...))`，但会同时返回「当前选中的命令」`parsed_command`（这里是 `Run` 的 `Command`）。
- **resolve_callable** 用的是 `parsed_command`（选中的命令）来决定调用谁，所以得到的是 `run实例.__call__`，而不是 `atom_cli实例.__call__`。
- 因此：**`AtomCli.__call__` 只会在「没有选子命令、只运行根命令」时被调用**（例如只打 `atom`）；一旦选了 `run`，就只执行 `Run.__call__`。

---

## 三、Cappa 源码里「谁调用了 __call__」

### 3.1 解析阶段：`base.parse_command` → `Command.parse_command`

```python
# cappa/base.py 中 invoke_async 里：
command, parsed_command, instance, concrete_output, state = parse_command(
    obj=AtomCli, argv=..., ...
)
# command      = 根 Command(AtomCli)
# parsed_command = 选中的 Command(Run)   ← 关键：选了子命令时是「子命令」的 Command
# instance     = AtomCli(subcmd=Run(host='127.0.0.1', port=8000, ...))
```

也就是说：**同一个 `instance` 是根实例，但「要执行哪个命令」由 `parsed_command` 表示。**

### 3.2 解析「要调用的函数」：`resolve_invoke_handler(parsed_command, ...)`

当没有在 `@command(invoke=...)` 里指定 `invoke` 时，Cappa 会用实例的 `__call__` 作为 handler（来自 cappa 的 invoke.py）：

```python
# cappa/invoke.py
def resolve_invoke_handler(
    command: Command[C], implicit_deps: dict[Hashable, Any]
) -> Callable[..., C]:
    fn = command.invoke   # 你没写 invoke，所以是 None

    if not fn:
        command_type = cast(Hashable, command.cmd_cls)   # 选中的命令类，例如 Run
        instance = implicit_deps.get(command_type)       # 对应的实例 run_instance
        if callable(instance):
            return instance.__call__   # 返回 run_instance.__call__
        ...
```

这里传入的 `command` 是 **parsed_command**（Run 的 Command），所以取到的是 `run_instance.__call__`，不是 `AtomCli` 的。

### 3.3 真正执行：`Resolved.get_async` → `_get_result` / `_get_result_async`

```python
# cappa/invoke.py 的 Resolved
def _get_result(cls, stack, callable, *args, **kwargs) -> Any:
    result = callable(*args, **kwargs)   # 这里 callable = run_instance.__call__
    ...
```

所以：**是 Cappa 在「执行阶段」调用了 `run_instance.__call__()`，从而进入你的 `Run.__call__`。**

---

## 四、两种执行路径对比

### 情况 A：执行 `atom run --port 8000`（有子命令）

| 步骤 | 说明 |
|------|------|
| 解析 | `parsed_command` = Run 的 Command，`instance` = AtomCli(subcmd=Run(...)) |
| 选 handler | resolve_invoke_handler(parsed_command, ...) → **run_instance.__call__** |
| 执行 | 只调用 **Run.__call__(run_instance)** → 内部调 `run(host=..., port=8000, ...)` |
| AtomCli.__call__ | **不会被调用** |

### 情况 B：执行 `atom`（无子命令）

| 步骤 | 说明 |
|------|------|
| 解析 | `parsed_command` = AtomCli 的 Command，`instance` = AtomCli(subcmd=None) |
| 选 handler | resolve_invoke_handler(parsed_command, ...) → **atom_cli_instance.__call__** |
| 执行 | 只调用 **AtomCli.__call__(atom_cli_instance)** → 你代码里 `if self.subcmd is not None` 为 False，什么都不做 |
| Run.__call__ | 不会执行 |

所以：**Cappa 的设计是「只调用当前选中的那一层命令的 handler」**，不会先调根再调子。

---

## 五、用极简代码模拟「Cappa 在做什么」

下面这段不是 Cappa 源码，而是用最小代码模拟「解析 → 选 handler → 调用」的逻辑，帮助理解谁在什么时候被调用。

```python
from dataclasses import dataclass
from typing import Callable

# ---------- 1. 解析阶段（简化）：根据 argv 决定选哪个命令、并构造实例 ----------
def parse_command(CommandCls, argv: list[str]):
    # 实际 Cappa 会用 backend 解析 argv，这里直接模拟 "run" 子命令被选中
    root_instance = CommandCls(subcmd=Run(host="127.0.0.1", port=8000))
    parsed_command_cls = Run  # 选中的是 Run
    return root_instance, parsed_command_cls

# ---------- 2. 根据「选中的命令」解析出要调用的函数 ----------
def resolve_invoke_handler(parsed_command_cls, root_instance):
    # 从根实例里取出「选中的子命令实例」
    if hasattr(root_instance, "subcmd") and root_instance.subcmd is not None:
        subcmd_instance = root_instance.subcmd
        if isinstance(subcmd_instance, parsed_command_cls):
            return subcmd_instance.__call__  # 返回 Run 实例的 __call__
    # 没选子命令时，就调用根实例的 __call__
    return root_instance.__call__

# ---------- 3. 执行：只调用上面得到的那个 callable ----------
def invoke(CommandCls, argv: list[str]):
    root_instance, parsed_command_cls = parse_command(CommandCls, argv)
    handler = resolve_invoke_handler(parsed_command_cls, root_instance)
    handler()  # 只调这一次：要么 Run.__call__，要么 AtomCli.__call__

# ---------- 你的 CLI 类（示意） ----------
@dataclass
class Run:
    host: str
    port: int

    def __call__(self):
        print("Run.__call__ 被调用了", self.port)

@dataclass
class AtomCli:
    subcmd: Run | None = None

    def __call__(self):
        if self.subcmd is not None:
            self.subcmd()

# 模拟：用户执行 atom run --port 8000
invoke(AtomCli, ["run", "--port", "8000"])  # 输出: Run.__call__ 被调用了 8000
```

可以看到：**真正被调用的只有「选中的那一个」handler（这里是 `Run.__call__`）**；`AtomCli.__call__` 不会在「有子命令」时被调用。

---

## 六、总结

1. **`__call__` 何时被调用**  
   Cappa 在「执行阶段」会根据 **parsed_command**（选中的命令）解析出一个可调用对象；若该命令类没有配置 `invoke=...`，就用**该命令实例的 `__call__`**。  
   因此：**选中的是哪个命令，就只调用那个命令实例的 `__call__`**。

2. **`atom run` 时**  
   选中的是 `Run`，所以只会执行 `Run` 实例的 `__call__`；`AtomCli.__call__` 不会执行。

3. **`atom` 不加子命令时**  
   选中的是根命令 `AtomCli`，会执行 `AtomCli` 实例的 `__call__`；你代码里因为 `subcmd is None`，所以不会再去调 `self.subcmd()`。

4. **设计意图**  
   Cappa 采用「单层调用」：只调用当前选中的那一层命令的 handler（默认就是该层的 `__call__`），而不是「先根后子」的两步调用。这样逻辑清晰，也便于每层命令独立处理自己的参数和依赖。

如果你愿意，我可以再根据你当前的 `backend/cli.py` 画一版「仅针对你项目」的调用链（只标出函数名和文件位置），方便你在 IDE 里打断点跟踪。

# 详解 cli.py 第 96-97 行：Output 与 invoke_async

```python
output = cappa.Output(error_format=f'{error_format}\n{output_help}')
asyncio.run(cappa.invoke_async(AtomCli, version=__version__, output=output))
```

下面分「是什么」「为什么」「内部怎么用」三部分说明，并给出可运行的示例。

---

## 一、第一行：`cappa.Output(error_format=...)`

### 1.1 是什么

- **`cappa.Output`** 是 Cappa 的「输出槽」：统一负责把 CLI 的**正常输出**和**错误输出**写到 stdout/stderr，并按你给的格式渲染。
- **`error_format`** 是「错误信息的模板字符串」。当 Cappa 要打印错误（例如参数错误、`--help` 请求、解析失败）时，会用这个模板把 `message`、`short_help`、`prog` 等填进去，再输出到 **stderr**。

你项目里：

- `error_format` 来自 `cappa.output` 的默认值：`"{short_help}\n\n[red]Error[/red]: {message}"`。
- `output_help` 是你自己加的：`'\n更多信息，尝试 "[cyan]--help[/]"'`。
- 所以最终：

  ```text
  error_format = "{short_help}\n\n[red]Error[/red]: {message}\n更多信息，尝试 \"[cyan]--help[/]\""
  ```

也就是说：**除了默认的「简短帮助 + 红色 Error + 错误信息」之外，再追加一行「更多信息，尝试 --help」的提示。**

### 1.2 所以然：Output 在 Cappa 里怎么被用

- **正常输出**（如 `--version`、帮助正文）：用 `Output.output_format`，写到 `output_console`（默认 stdout）。
- **错误/退出**（如参数错误、`Exit`）：用 `Output.error_format`，写到 `error_console`（默认 stderr）。

错误输出有两处会用到你传的 `output`（及其中的 `error_format`）：

1. **解析阶段出错**（`cappa/command.py` 里 `Command.parse_command`）  
   例如用户输入非法参数，backend 抛出 `Exit` 或 `ValueError`，然后：

   ```python
   output.exit(exc, help=help, short_help=short_help)
   ```

2. **执行阶段抛出 Exit**（`cappa/invoke.py` 里 `Resolved.handle_exit`）  
   例如你的子命令里抛了 `raise Exit("...")`，会被捕获并：

   ```python
   output.exit(e)
   ```

而 `Output.exit()` 内部（`cappa/output.py`）会：

- 若 `e.code == 0`：走 `self.output(...)`，用 `output_format`。
- 否则：走 `self.error(e, help=help, short_help=short_help)`。

`self.error()` 里会调用：

```python
message = self._format_message(
    self.error_console, message, self.error_format, **context
)
```

这里 `**context` 里就包含你传的 `help`、`short_help`。`_format_message` 里会用：

```python
final_context = {**inner_context, **rendered_context}  # prog, code, message, short_help, help
return Text.from_markup(format.format(**final_context).strip())
```

所以 **`error_format` 里可用的占位符**有：`prog`、`code`、`message`、`short_help`、`help`。你写的模板会在每次「错误输出」时被 `str.format(**final_context)` 渲染一次，再交给 Rich 的 `Text.from_markup` 做颜色等渲染。

### 1.3 代码示例：只看 Output 和 error_format

下面这段可以不依赖 Cappa 的解析，直接体会「Output + error_format」的效果：

```python
import sys
from dataclasses import dataclass

# 模拟 cappa.output 的简化版
class Console:
    def __init__(self, file=sys.stderr):
        self.file = file
    def print(self, msg):
        print(msg, file=self.file)

@dataclass
class Output:
    error_format: str = "{short_help}\n\n[red]Error[/red]: {message}"

    def error(self, message, **context):
        # 简化：不渲染 Rich 标记，只做 format
        ctx = {"short_help": context.get("short_help", ""), "message": message}
        out = self.error_format.format(**ctx)
        print(out, file=sys.stderr)

# 默认
out_default = Output()
out_default.error("Unknown option: --foo", short_help="usage: atom run [--port INT]")
# 输出:
# usage: atom run [--port INT]
#
# [red]Error[/red]: Unknown option: --foo

# 你项目里的：在默认格式后追加 output_help
output_help = '\n更多信息，尝试 "[cyan]--help[/]"'
out_custom = Output(error_format=f'{out_default.error_format}\n{output_help}')
out_custom.error("Unknown option: --foo", short_help="usage: atom run [--port INT]")
# 输出会在上面基础上多一行：
# 更多信息，尝试 "[cyan]--help[/]"
```

所以：**第一行的作用 = 创建一个「错误输出格式」被定制过的 Output，后面 Cappa 所有错误都会通过它打到 stderr，并带上你追加的「尝试 --help」提示。**

---

## 二、第二行：`asyncio.run(cappa.invoke_async(...))`

### 2.1 是什么

- **`cappa.invoke_async(AtomCli, version=..., output=output)`**：Cappa 的**异步入口**，会解析命令行、解析出要执行的命令，然后**在异步上下文中**执行该命令（并可能执行 async 的 Dep 等），最后把结果返回。
- **`asyncio.run(...)`**：在**当前线程**里启动一个全新的事件循环，运行传入的协程直到结束，然后关闭循环。它是「跑一个 async 主函数」的标准写法。

合在一起：**用默认事件循环跑一遍「解析 + 执行 AtomCli」这条异步链路，并把上面构造的 `output` 传给 Cappa，让所有输出（含错误）都走你的格式。**

### 2.2 所以然：为什么是 async，以及 output 怎么传进去

- Cappa 为了统一支持：
  - 同步/异步的 **command handler**（如你的 `Run.__call__`）；
  - 同步/异步的 **Dep**（依赖注入）；
  所以内部用 **async** 抽象：入口是 `invoke_async`，内部用 `async with resolved.get_async(output=concrete_output)` 执行命令。  
  即使你的 `Run.__call__` 是同步的，Cappa 也会在 async 上下文中调用它（同步 callable 直接 `callable()` 返回结果，不会 await）。
- **output 的传递路径**：
  1. `invoke_async(..., output=output)` 里调用 `parse_command(..., output=output)`。
  2. `parse_command` 里执行 `concrete_output = _coalesce_output(output, theme, color)`：若你传了 `output`，就复用你的实例（只可能再调 `.theme(theme)`、`.color(False)`），所以 **你设置的 `error_format` 会一直保留**。
  3. 解析出错时，`Command.parse_command` 里用的是这个 `concrete_output` 调 `output.exit(...)`，所以用的是你的 `error_format`。
  4. 执行阶段 `resolve_callable(..., output=concrete_output)` 得到 `resolved`，然后 `resolved.get_async(output=concrete_output)`；若执行中抛 `Exit`，`handle_exit(output)` 里同样用这个 `output.exit(e)`，错误格式仍然是你定的。

所以：**第二行的作用 = 用 asyncio 跑 Cappa 的完整「解析→执行」流程，并把同一份 Output（含你自定义的 error_format）贯穿解析和执行，保证所有错误提示都带「尝试 --help」。**

### 2.3 为何不用同步的 `invoke`

Cappa 同时提供：

- `cappa.invoke(AtomCli, ...)`：同步版，内部用 `resolved.call(output=...)`，不涉及事件循环。
- `cappa.invoke_async(AtomCli, ...)`：异步版，需要 `asyncio.run()` 或已在 async 环境中。

你项目选用 `invoke_async + asyncio.run` 的原因常见有：

- 与其它 async 组件一致（例如以后 handler 或 Dep 要写成 async）；
- 或只是沿用了某模板的写法。

若当前没有任何 async 逻辑，改成同步入口效果等价：

```python
def main() -> None:
    output = cappa.Output(error_format=f'{error_format}\n{output_help}')
    cappa.invoke(AtomCli, version=__version__, output=output)
```

两行代码的「所以然」总结：

- **第一行**：定制「错误输出长什么样、写到哪里」——通过 `Output(error_format=...)` 在默认错误格式后追加 `output_help`，并把这个 Output 交给 Cappa。
- **第二行**：在 asyncio 里跑 Cappa 的解析与执行，并把上面这个 Output 一路传下去，使解析错误和执行中的 Exit 都按你的格式输出到 stderr。

---

## 三、完整小示例：两行合在一起的效果

下面是一个最小可运行示例，演示「自定义 error_format + invoke_async」在出错时如何表现（需在项目里跑，因为依赖 `backend` 和 cappa）：

```python
# 在项目根目录: python -c "from backend.cli import main; main()"  # 正常
# 或故意传错: python -m backend.cli run --port abc  # 触发错误输出

# 模拟「用户输入错误」时 Cappa 内部会怎么做（不启动真实 CLI）：
import asyncio
import cappa
from cappa.output import error_format

output_help = '\n更多信息，尝试 "[cyan]--help[/]"'
output = cappa.Output(error_format=f'{error_format}\n{output_help}')

# 故意传非法参数，触发解析错误，观察 stderr
asyncio.run(cappa.invoke_async(
    __import__('backend.cli', fromlist=['AtomCli']).AtomCli,
    argv=['run', '--port', 'not-a-number'],
    version='0.1.0',
    output=output,
))
```

你会看到 stderr 上出现：简短用法、红色 Error、错误信息，以及你追加的「更多信息，尝试 --help」一行。这就是那两行代码协作后的效果。

"""CLI 入口（参照 FBA cli，精简版）"""
import os
import sys
from dataclasses import dataclass
from typing import Annotated
import asyncio
import cappa
from cappa.output import error_format
import uvicorn
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from backend import __version__
from backend.core.conf import settings



output_help = '\n更多信息，尝试 "[cyan]--help[/]"'


def run(host: str, port: int, reload: bool, workers: int) -> None:
    url = f'http://{host}:{port}'
    docs_url = url + settings.FASTAPI_DOCS_URL
    redoc_url = url + settings.FASTAPI_REDOC_URL
    openapi_url = url + (settings.FASTAPI_OPENAPI_URL or '')

    panel_content = Text()
    panel_content.append('Python 版本：', style='bold cyan')
    panel_content.append(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}', style='white')
    
    panel_content.append('\nAPI 请求地址: ', style='bold cyan')
    panel_content.append(f'{url}{settings.FASTAPI_API_V1_PATH}', style='blue')
    
    panel_content.append('\n\n环境模式：', style='bold green')
    env_style = 'yellow' if settings.ENVIRONMENT == 'dev' else 'green'
    panel_content.append(f'{settings.ENVIRONMENT.upper()}', style=env_style)
    
    if settings.ENVIRONMENT == 'dev':
        panel_content.append(f'\n\n📖 Swagger 文档: {docs_url}', style='bold magenta')
        panel_content.append(f'\n📚 Redoc   文档: {redoc_url}', style='bold magenta')
        panel_content.append(f'\n📡 OpenAPI JSON: {openapi_url}', style='bold magenta')

    console = Console()
    console.print(Panel(panel_content, title=f'atom (v{__version__})', border_style='purple', padding=(1, 2)))

    uvicorn.run(
        app='backend.main:app',
        host=host,
        port=port,
        reload=reload,
        reload_excludes=[os.path.abspath('.venv')] if os.path.exists('.venv') else [],
        workers=workers,
    )


@cappa.command(help='运行 API 服务', default_long=True)
@dataclass
class Run:
    host: Annotated[
        str,
        cappa.Arg(
            default='127.0.0.1',
            help='提供服务的主机 IP 地址，对于本地开发，请使用 `127.0.0.1`。'
            '要启用公共访问，例如在局域网中，请使用 `0.0.0.0`',
        ),
    ]
    port: Annotated[
        int,
        cappa.Arg(default=8000, help='提供服务的主机端口号'),
    ]
    no_reload: Annotated[
        bool,
        cappa.Arg(default=False, help='禁用在（代码）文件更改时自动重新加载服务器'),
    ]
    workers: Annotated[
        int,
        cappa.Arg(default=1, help='使用多个工作进程，必须与 `--no-reload` 同时使用'),
    ]

    def __call__(self) -> None:
        run(host=self.host, port=self.port, reload=not self.no_reload, workers=self.workers)


@cappa.command(help='Atom 后端命令行界面', default_long=True)
@dataclass
class AtomCli:
    subcmd: cappa.Subcommands[Run | None] = None

    def __call__(self) -> None:
        if self.subcmd is not None:
            self.subcmd()


def main() -> None:
    output = cappa.Output(error_format=f'{error_format}\n{output_help}')
    asyncio.run(cappa.invoke_async(AtomCli, version=__version__, output=output))

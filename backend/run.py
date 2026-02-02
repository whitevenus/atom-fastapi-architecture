import os

import uvicorn

if __name__ == '__main__':
    # 为什么独立此启动文件：https://stackoverflow.com/questions/64003384

    # DEBUG:
    # 如果你喜欢在 IDE 中进行 DEBUG，可在 IDE 中直接右键启动此文件
    # 如果你喜欢通过 print 方式进行调试，建议使用 cli run 方式启动服务

    # Warning:
    # 如果你正在通过 python 命令启动此文件，请遵循以下事宜：
    # 使用 uv 在项目根目录执行 uv sync 后，可用 uv run backend/run.py 或 uv run atom run
    uvicorn.run(
        app='backend.main:app',
        host='127.0.0.1',
        port=8000,
        reload=True,
        reload_excludes=[os.path.abspath('.venv')] if os.path.exists('.venv') else [],
    )

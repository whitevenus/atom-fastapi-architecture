"""路径配置"""
from pathlib import Path

# 项目根目录（backend 目录）
BASE_PATH = Path(__file__).resolve().parent.parent

# 环境变量
ENV_FILE_PATH = BASE_PATH / ".env.dev"
ENV_EXAMPLE_FILE_PATH = BASE_PATH / ".env.example"

# 日志
LOG_DIR = BASE_PATH / "log"

# 静态资源目录
STATIC_DIR = BASE_PATH / "static"

# 上传文件目录
UPLOAD_DIR = STATIC_DIR / "upload"

# 国际化文件目录
LOCALE_DIR = BASE_PATH / "locale"

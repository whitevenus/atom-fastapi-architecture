"""应用入口（由 registrar 统一注册）"""
from backend.core.registrar import register_app

app = register_app()

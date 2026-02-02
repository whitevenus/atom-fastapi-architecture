"""聚合各模块路由（参照 FBA app/router）"""
from fastapi import APIRouter

from backend.app.demo.api import router as demo_router
from backend.core.conf import settings

api = APIRouter(prefix=settings.FASTAPI_API_V1_PATH)
api.include_router(demo_router)

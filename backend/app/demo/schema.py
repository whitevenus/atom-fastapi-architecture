"""示例请求/响应模型（对应 FBA schema 层）"""
from pydantic import BaseModel, ConfigDict


class DemoItemCreate(BaseModel):
    title: str
    description: str | None = None


class DemoItemUpdate(BaseModel):
    title: str | None = None
    description: str | None = None


class DemoItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    created_at: str | None = None
    updated_at: str | None = None

"""示例接口（对应 FBA api 层）"""
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.demo.schema import DemoItemCreate, DemoItemOut
from backend.app.demo.service import create_item, list_items
from backend.database.db import CurrentSession

router = APIRouter(prefix="/demo", tags=["示例"])


@router.get("/items", response_model=list[DemoItemOut])
async def get_items(
    db: CurrentSession,
    skip: int = 0,
    limit: int = 10,
) -> list[DemoItemOut]:
    return await list_items(db, skip=skip, limit=limit)


@router.post("/items", response_model=DemoItemOut)
async def post_item(
    db: CurrentSession,
    body: DemoItemCreate,
) -> DemoItemOut:
    return await create_item(db, body)

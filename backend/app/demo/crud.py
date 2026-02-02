"""示例数据访问（对应 FBA crud 层）"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.demo.model import DemoItem


async def get_list(session: AsyncSession, skip: int = 0, limit: int = 10) -> list[DemoItem]:
    result = await session.execute(select(DemoItem).offset(skip).limit(limit))
    return list(result.scalars().all())


async def get_by_id(session: AsyncSession, item_id: int) -> DemoItem | None:
    result = await session.execute(select(DemoItem).where(DemoItem.id == item_id))
    return result.scalar_one_or_none()


async def create(session: AsyncSession, title: str, description: str | None = None) -> DemoItem:
    item = DemoItem(title=title, description=description)
    session.add(item)
    await session.flush()
    await session.refresh(item)
    return item

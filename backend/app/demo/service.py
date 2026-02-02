"""示例业务逻辑（对应 FBA service 层）"""
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.demo.crud import create as crud_create, get_list as crud_list
from backend.app.demo.schema import DemoItemCreate, DemoItemOut


async def list_items(session: AsyncSession, skip: int = 0, limit: int = 10) -> list[DemoItemOut]:
    items = await crud_list(session, skip=skip, limit=limit)
    return [
        DemoItemOut(
            id=o.id,
            title=o.title,
            description=o.description,
            created_at=o.created_at.isoformat() if o.created_at else None,
            updated_at=o.updated_at.isoformat() if o.updated_at else None,
        )
        for o in items
    ]


async def create_item(session: AsyncSession, data: DemoItemCreate) -> DemoItemOut:
    item = await crud_create(session, title=data.title, description=data.description)
    return DemoItemOut(
        id=item.id,
        title=item.title,
        description=item.description,
        created_at=item.created_at.isoformat() if item.created_at else None,
        updated_at=item.updated_at.isoformat() if item.updated_at else None,
    )

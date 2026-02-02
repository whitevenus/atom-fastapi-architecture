"""数据库引擎与会话"""
from collections.abc import AsyncGenerator
import sys
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy import URL, MetaData
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from backend.common.enums import DataBaseType
from backend.common.model import MappedBase
from backend.core.conf import settings
from backend.utils.log import log


def create_database_url(*, unittest: bool = False, with_database: bool = True) -> URL:
    """
    创建数据库链接

    :param unittest: 是否用于单元测试
    :param with_database: 是否包含数据库名（创建数据库时不需要）
    :return:
    """
    if with_database:
        database = settings.DATABASE_SCHEMA if not unittest else f'{settings.DATABASE_SCHEMA}_test'
    else:
        database = None if DataBaseType.mysql == settings.DATABASE_TYPE else 'postgres'

    url = URL.create(
        drivername='mysql+asyncmy' if DataBaseType.mysql == settings.DATABASE_TYPE else 'postgresql+asyncpg',
        username=settings.DATABASE_USER,
        password=settings.DATABASE_PASSWORD,
        host=settings.DATABASE_HOST,
        port=settings.DATABASE_PORT,
        database=database,
    )
    if DataBaseType.mysql == settings.DATABASE_TYPE and with_database:
        url = url.update_query_dict({'charset': settings.DATABASE_CHARSET})
    return url


def register_database(
    name: str,
    url: str | URL,
    *,
    metadata_: MetaData | None = None,
    **engine_kw: Any,
) -> None:
    """
    注册一个数据库：创建 engine 和 sessionmaker, 并存入字典。
    :param name: 库名(如 "default", "analytics")
    :param url: 连接 URL
    :param metadata_: 该库建表用的 metadata, 不传则用 MappedBase.metadata
    :param engine_kw: 透传给 create_async_engine 的额外参数
    """
    if name in _engines:
        return
    base_kw = {
        'echo': settings.DATABASE_ECHO,
        'echo_pool': settings.DATABASE_POOL_ECHO,
        'future': True,
        # 中等并发
        'pool_size': 10, # 低：- 高：+
        'max_overflow': 20,  # 低：- 高：+
        'pool_timeout': 30,  # 低：+ 高：-
        'pool_recycle': 3600,  # 低：+ 高：-
        'pool_pre_ping': True,  # 低：False 高：True
        'pool_use_lifo': False,  # 低：False 高：True
    }
    base_kw.update(engine_kw)
    try:
        _engines[name] = create_async_engine(url, **base_kw)
    except Exception as e:
        log.error(f'数据库 [{name}] 连接失败 {e}')
        sys.exit()
    _sessions[name] = async_sessionmaker(bind=_engines[name], class_=AsyncSession, autoflush=False, expire_on_commit=False)
    _metadata_by_name[name] = metadata_ if metadata_ is not None else MappedBase.metadata


def get_engine(name: str) -> AsyncEngine:
    """按名字获取引擎，不存在则 KeyError"""
    if name not in _engines:
        raise KeyError(f'未注册的数据库: {name}')
    return _engines[name]

def get_session_factory(name: str) -> async_sessionmaker[AsyncSession | Any]:
    """按名字获取会话工厂，不存在则 KeyError"""
    if name not in _sessions:
        raise KeyError(f'未注册的会话工厂: {name}')
    return _sessions[name]

async def get_db_by_name(engine_name: str = 'default') -> AsyncGenerator[AsyncSession, None]:
    """按库名获取数据库会话"""
    factory = get_session_factory(engine_name)
    async with factory() as session:
        yield session

async def get_db_transaction_by_name(engine_name: str = 'default') -> AsyncGenerator[AsyncSession, None]:
    """按库名获取带事务的数据库会话"""
    factory = get_session_factory(engine_name)
    async with factory.begin() as session:
        yield session

async def create_tables(engine_name: str = 'default') -> None:
    """
    创建数据库表。
    :param engine_name: 目标库名，默认 "default"（主库）
    """
    engine = get_engine(engine_name)
    metadata = _metadata_by_name.get(engine_name, MappedBase.metadata)
    async with engine.begin() as conn:
        await conn.run_sync(metadata.create_all)

async def drop_tables(engine_name: str = 'default') -> None:
    """
    丢弃数据库表。
    :param engine_name: 目标库名，默认 "default"（主库）
    """
    engine = get_engine(engine_name)
    metadata = _metadata_by_name.get(engine_name, MappedBase.metadata)
    async with engine.begin() as conn:
        await conn.run_sync(metadata.drop_all)



# ===================== 多库注册表 =====================
_engines: dict[str, AsyncEngine] = {}
_sessions: dict[str, async_sessionmaker[AsyncSession | Any]] = {}
# 每个库使用哪套 metadata 建表（默认用 MappedBase.metadata）
_metadata_by_name: dict[str, MetaData] = {}

DEFAULT_DATABASE_URL = create_database_url()
register_database('default', DEFAULT_DATABASE_URL)

# 若配置了第二库（如分析库），可在此处注册，例如：
# if getattr(settings, 'DATABASE_ANALYTICS_HOST', None):
#     url_analytics = create_database_url(...)  # 或用单独配置拼 URL
#     register_database('analytics', url_analytics)


CurrentSession = Annotated[AsyncSession, Depends(get_db_by_name)]
# CurrentSessionByName = Annotated[AsyncSession, Depends(get_db_by_name)]

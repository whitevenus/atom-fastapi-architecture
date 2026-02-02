from datetime import datetime
from typing import Any, Protocol

from starlette_context.ctx import _Context, context
from backend.core.singleton import Singleton

class TypedContextProtocol(Protocol):
    perf_time: float
    start_time: datetime

    ip: str
    country: str | None
    region: str | None
    city: str | None

    user_agent: str | None
    os: str | None
    browser: str | None
    device: str | None

    permission: str | None
    language: str


# 联合元类：Protocol 的元类 + Singleton，使 TypedContext 既能继承 Protocol 又是单例
# 防止元类冲突（如 Protocol 的元类是 _ProtocolMeta，而 Singleton 的元类是 type）
class _SingletonProtocolMeta(type(Protocol), Singleton):
    pass


class TypedContext(TypedContextProtocol, _Context, metaclass=_SingletonProtocolMeta):
    def __getattr__(self, name: str) -> Any:
        return context.get(name)

    def __setattr__(self, name: str, value: Any) -> None:
        context[name] = value
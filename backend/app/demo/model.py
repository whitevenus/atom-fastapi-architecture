"""示例模型（对应 FBA model 层）"""
from sqlalchemy.orm import Mapped, mapped_column

from backend.common.model import Base


class DemoItem(Base):
    """示例表"""

    __tablename__ = "demo_item"
    __table_args__ = {"comment": "示例项"}

    title: Mapped[str] = mapped_column(index=True, comment="标题")
    description: Mapped[str | None] = mapped_column(default=None, comment="描述")

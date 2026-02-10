"""示例模型（对应 FBA model 层）"""
from sqlalchemy.orm import Mapped, mapped_column

from backend.common.model import Base, UserMixin, id_key


class DemoItem(Base, UserMixin):
    """示例表"""

    __tablename__ = "demo_item"
    __table_args__ = {"comment": "示例项"}
    
    id: Mapped[id_key] = mapped_column(init=False)  # 主键
    title: Mapped[str] = mapped_column(index=True, comment="标题")
    description: Mapped[str | None] = mapped_column(default=None, comment="描述")

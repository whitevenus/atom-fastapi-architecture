from datetime import datetime


from pydantic import BaseModel, ConfigDict

from backend.common.enums import PrimaryKeyType
from backend.core.conf import settings
from backend.utils.timezone import TimeZone

timezone_utils = TimeZone()


class SchemaBase(BaseModel):
    """基础模型配置"""

    model_config = ConfigDict(
        use_enum_values=True,
        json_encoders={
            datetime: lambda x: (
                timezone_utils.to_str(timezone_utils.from_datetime(x))
                if x.tzinfo is not None and x.tzinfo != timezone_utils.tz_info
                else timezone_utils.to_str(x)
            ),
        },
    )

    if PrimaryKeyType.snowflake == settings.DATABASE_PK_MODE:
        from pydantic import field_serializer

        # 雪花算法主键 ID 序列化（为保证前端精度缺失这里转为字符串）
        @field_serializer('id', check_fields=False)
        def serialize_id(self, value: int) -> str | int:
            if self.model_config.get('from_attributes'):
                return str(value)
            return value
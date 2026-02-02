import dataclasses

@dataclasses.dataclass
class SnowflakeInfo:
    timestamp: int
    datetime: str
    datacenter_id: int
    worker_id: int
    sequence: int
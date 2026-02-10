import dataclasses


@dataclasses.dataclass
class IpInfo:
    ip: str
    country: str | None
    region: str | None
    city: str | None


@dataclasses.dataclass
class UserAgentInfo:
    user_agent: str | None
    os: str | None
    browser: str | None
    device: str | None



@dataclasses.dataclass
class SnowflakeInfo:
    timestamp: int
    datetime: str
    datacenter_id: int
    worker_id: int
    sequence: int
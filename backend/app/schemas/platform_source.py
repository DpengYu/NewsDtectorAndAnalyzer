from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.platform_source import Platform


class PlatformSourceBase(BaseModel):
    platform: Platform
    keyword: str
    enabled: bool = True


class PlatformSourceCreate(PlatformSourceBase):
    pass


class PlatformSourceUpdate(BaseModel):
    platform: Optional[Platform] = None
    keyword: Optional[str] = None
    enabled: Optional[bool] = None


class PlatformSource(PlatformSourceBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
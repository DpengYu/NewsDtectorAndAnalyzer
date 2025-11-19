from pydantic import BaseModel
from typing import Optional, Dict, Any, TYPE_CHECKING
from datetime import datetime

if TYPE_CHECKING:
    from app.schemas.ai_analysis import AIAnalysis


class ContentItemBase(BaseModel):
    platform: str
    title: str
    url: str
    author: Optional[str] = None
    cover_url: Optional[str] = None
    content: Optional[str] = None
    publish_time: Optional[datetime] = None
    raw_data: Optional[Dict[str, Any]] = None


class ContentItemCreate(ContentItemBase):
    pass


class ContentItemUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    cover_url: Optional[str] = None
    content: Optional[str] = None
    publish_time: Optional[datetime] = None
    raw_data: Optional[Dict[str, Any]] = None


class ContentItem(ContentItemBase):
    id: int
    fetch_time: datetime

    class Config:
        from_attributes = True


class ContentItemWithAnalysis(ContentItem):
    ai_analysis: Optional["AIAnalysis"] = None
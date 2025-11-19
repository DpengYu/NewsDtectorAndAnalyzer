from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class Platform(str, enum.Enum):
    YOUTUBE = "youtube"
    REDDIT = "reddit"
    WEIBO = "weibo"
    DOUYIN = "douyin"
    WECHAT = "wechat"


class PlatformSource(Base):
    __tablename__ = "platform_sources"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(Enum(Platform), nullable=False)
    keyword = Column(String, nullable=False)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<PlatformSource(platform={self.platform}, keyword={self.keyword})>"
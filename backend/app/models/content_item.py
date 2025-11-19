from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class ContentItem(Base):
    __tablename__ = "content_items"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String, nullable=False)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False, unique=True)
    author = Column(String)
    cover_url = Column(String)
    content = Column(Text)  # 文本内容
    publish_time = Column(DateTime(timezone=True))
    fetch_time = Column(DateTime(timezone=True), server_default=func.now())
    raw_data = Column(JSON)

    # Relationships
    ai_analysis = relationship("AIAnalysis", back_populates="content", uselist=False)

    def __repr__(self):
        return f"<ContentItem(title={self.title}, platform={self.platform})>"
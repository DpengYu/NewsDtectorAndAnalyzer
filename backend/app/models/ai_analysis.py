from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class AIAnalysis(Base):
    __tablename__ = "ai_analyses"

    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(Integer, ForeignKey("content_items.id"), nullable=False, unique=True)
    score = Column(Float, nullable=False)  # 0-1 score for viral potential
    summary = Column(String, nullable=False)  # AI summary
    reasons = Column(JSON)  # List of reasons why it might go viral
    sentiment = Column(String)  # positive/negative/neutral
    engagement_prediction = Column(String)  # predicted engagement level
    viral_keywords = Column(JSON)  # keywords that might make it viral
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    content = relationship("ContentItem", back_populates="ai_analysis")

    def __repr__(self):
        return f"<AIAnalysis(content_id={self.content_id}, score={self.score})>"
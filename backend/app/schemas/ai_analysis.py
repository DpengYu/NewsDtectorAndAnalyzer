from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class AIAnalysisBase(BaseModel):
    score: float
    summary: str
    reasons: Optional[List[str]] = None
    sentiment: Optional[str] = None
    engagement_prediction: Optional[str] = None
    viral_keywords: Optional[List[str]] = None


class AIAnalysisCreate(AIAnalysisBase):
    content_id: int


class AIAnalysisUpdate(BaseModel):
    score: Optional[float] = None
    summary: Optional[str] = None
    reasons: Optional[List[str]] = None
    sentiment: Optional[str] = None
    engagement_prediction: Optional[str] = None
    viral_keywords: Optional[List[str]] = None


class AIAnalysis(AIAnalysisBase):
    id: int
    content_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AIAnalysisRequest(BaseModel):
    content_id: int


class ViralScoreResponse(BaseModel):
    score: float
    summary: str
    reasons: List[str]
    sentiment: str
    engagement_prediction: str
    viral_keywords: List[str]
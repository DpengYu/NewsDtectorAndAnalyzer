from typing import List, Optional, Any
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.api.deps import get_db, get_current_active_user
from app.models.user import User
from app.models.content_item import ContentItem
from app.schemas.content_item import (
    ContentItem as ContentItemSchema,
    ContentItemWithAnalysis,
)

router = APIRouter()


@router.get("/", response_model=List[ContentItemSchema])
def read_content_items(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    platform: Optional[str] = Query(None, description="Filter by platform"),
    time_range: Optional[int] = Query(None, description="Filter by last N hours"),
    keyword: Optional[str] = Query(None, description="Search keyword in title"),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Retrieve content items with optional filtering
    """
    query = db.query(ContentItem)

    # Apply filters
    if platform:
        query = query.filter(ContentItem.platform == platform)

    if keyword:
        query = query.filter(
            or_(
                ContentItem.title.contains(keyword),
                ContentItem.content.contains(keyword)
            )
        )

    if time_range:
        time_threshold = datetime.utcnow() - timedelta(hours=time_range)
        query = query.filter(ContentItem.fetch_time >= time_threshold)

    items = query.order_by(ContentItem.fetch_time.desc()).offset(skip).limit(limit).all()
    return items


@router.get("/{id}", response_model=ContentItemWithAnalysis)
def read_content_item(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get content item by ID with AI analysis
    """
    content = db.query(ContentItem).filter(ContentItem.id == id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content item not found")

    return content


@router.get("/stats/overview")
def get_content_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get overview statistics for dashboard
    """
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    # Today's new content
    today_content = db.query(ContentItem).filter(
        ContentItem.fetch_time >= today_start
    ).count()

    # Platform distribution
    platforms = db.query(
        ContentItem.platform,
        db.func.count(ContentItem.id).label('count')
    ).group_by(ContentItem.platform).all()

    platform_stats = [
        {"platform": platform, "count": count}
        for platform, count in platforms
    ]

    return {
        "today_content": today_content,
        "platform_stats": platform_stats,
        "total_content": db.query(ContentItem).count()
    }
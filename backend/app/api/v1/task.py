from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.api.deps import get_db, get_current_active_user
from app.models.user import User
from app.models.task_log import TaskLog, TaskStatus
from app.schemas.task_log import (
    TaskLog as TaskLogSchema,
    TaskExecution,
)

router = APIRouter()


@router.get("/logs", response_model=List[TaskLogSchema])
def get_task_logs(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50,
    status: TaskStatus = None,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get recent task logs
    """
    query = db.query(TaskLog)

    if status:
        query = query.filter(TaskLog.status == status)

    logs = query.order_by(TaskLog.run_time.desc()).offset(skip).limit(limit).all()
    return logs


@router.post("/clean-data")
def clean_old_data(
    *,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks,
    days: int = 30,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Clean old data from database
    """
    if days <= 0:
        raise HTTPException(
            status_code=400,
            detail="Days must be a positive number"
        )

    # Schedule background cleanup
    background_tasks.add_task(
        cleanup_old_data_task,
        db,
        days
    )

    return {"message": f"Data cleanup scheduled for the last {days} days"}


@router.post("/fetch-all")
def trigger_fetch_all(
    *,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Trigger fetch for all enabled platform sources
    """
    from app.models.platform_source import PlatformSource
    from app.services.fetcher_service import FetcherService

    # Get all enabled sources
    sources = db.query(PlatformSource).filter(PlatformSource.enabled == True).all()

    if not sources:
        return {"message": "No enabled platform sources found"}

    # Schedule background fetch
    background_tasks.add_task(
        fetch_all_sources_task,
        db,
        [source.id for source in sources]
    )

    return {
        "message": f"Fetch scheduled for {len(sources)} platform sources"
    }


@router.get("/stats")
def get_task_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get task execution statistics
    """
    # Task status counts
    status_counts = db.query(
        TaskLog.status,
        func.count(TaskLog.id).label('count')
    ).group_by(TaskLog.status).all()

    # Recent successful tasks (last 24 hours)
    from datetime import datetime, timedelta
    yesterday = datetime.utcnow() - timedelta(hours=24)

    recent_success = db.query(TaskLog).filter(
        TaskLog.status == TaskStatus.SUCCEEDED,
        TaskLog.run_time >= yesterday
    ).count()

    recent_failed = db.query(TaskLog).filter(
        TaskLog.status == TaskStatus.FAILED,
        TaskLog.run_time >= yesterday
    ).count()

    return {
        "status_distribution": [
            {"status": status.value, "count": count}
            for status, count in status_counts
        ],
        "recent_24h": {
            "success": recent_success,
            "failed": recent_failed
        },
        "total_tasks": db.query(TaskLog).count()
    }


async def cleanup_old_data_task(db: Session, days: int):
    """Background task to clean old data"""
    from datetime import datetime, timedelta
    from app.models.content_item import ContentItem
    from app.models.ai_analysis import AIAnalysis
    from app.models.task_log import TaskLog

    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Delete old AI analyses
        old_analyses = db.query(AIAnalysis).join(ContentItem).filter(
            ContentItem.fetch_time < cutoff_date
        ).all()

        for analysis in old_analyses:
            db.delete(analysis)

        # Delete old content items
        old_content = db.query(ContentItem).filter(
            ContentItem.fetch_time < cutoff_date
        ).all()

        for content in old_content:
            db.delete(content)

        # Delete old task logs (keep longer history for logs)
        old_logs_cutoff = datetime.utcnow() - timedelta(days=days * 3)  # Keep logs 3x longer
        old_logs = db.query(TaskLog).filter(
            TaskLog.run_time < old_logs_cutoff
        ).all()

        for log in old_logs:
            db.delete(log)

        db.commit()

    except Exception as e:
        db.rollback()
        print(f"Cleanup task failed: {str(e)}")


async def fetch_all_sources_task(db: Session, source_ids: List[int]):
    """Background task to fetch from all sources"""
    from app.services.fetcher_service import FetcherService

    try:
        fetcher = FetcherService(db)
        await fetcher.fetch_all_sources(source_ids)

    except Exception as e:
        print(f"Fetch task failed: {str(e)}")
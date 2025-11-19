from app.db.base import Base
from app.models.user import User
from app.models.platform_source import PlatformSource
from app.models.content_item import ContentItem
from app.models.task_log import TaskLog
from app.models.ai_analysis import AIAnalysis


def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=Base.metadata.bind)
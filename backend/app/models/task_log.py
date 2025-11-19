from sqlalchemy import Column, Integer, String, DateTime, Enum, Text
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class TaskLog(Base):
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String, nullable=False)
    status = Column(Enum(TaskStatus), nullable=False, default=TaskStatus.PENDING)
    message = Column(Text)
    details = Column(Text)  # Additional details like error traceback
    run_time = Column(DateTime(timezone=True), server_default=func.now())
    duration_seconds = Column(Integer)  # Duration in seconds

    def __repr__(self):
        return f"<TaskLog(task_name={self.task_name}, status={self.status})>"
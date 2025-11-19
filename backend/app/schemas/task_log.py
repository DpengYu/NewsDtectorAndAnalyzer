from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.task_log import TaskStatus


class TaskLogBase(BaseModel):
    task_name: str
    status: TaskStatus = TaskStatus.PENDING
    message: Optional[str] = None
    details: Optional[str] = None
    duration_seconds: Optional[int] = None


class TaskLogCreate(TaskLogBase):
    pass


class TaskLogUpdate(BaseModel):
    status: Optional[TaskStatus] = None
    message: Optional[str] = None
    details: Optional[str] = None
    duration_seconds: Optional[int] = None


class TaskLog(TaskLogBase):
    id: int
    run_time: datetime

    class Config:
        from_attributes = True


class TaskExecution(BaseModel):
    task_name: str
    success: bool
    message: Optional[str] = None
    duration_seconds: int
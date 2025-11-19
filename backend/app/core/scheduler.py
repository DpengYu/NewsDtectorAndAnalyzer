from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.redis import RedisJobStore
from apscheduler.executors.asyncio import AsyncIOExecutor
from app.core.config import settings
import logging

logging.basicConfig()

# Configure jobstores and executors
jobstores = {
    'default': RedisJobStore(
        host='localhost',
        port=6379,
        db=0
    )
}

executors = {
    'default': AsyncIOExecutor(),
}

# Set up the scheduler
scheduler = AsyncIOScheduler(
    jobstores=jobstores,
    executors=executors,
    timezone='UTC'
)

# Configure logging
scheduler.logger.setLevel(logging.INFO)


async def start_scheduler():
    """Start the scheduler"""
    if not scheduler.running:
        scheduler.start()


async def shutdown_scheduler():
    """Shutdown the scheduler"""
    if scheduler.running:
        scheduler.shutdown(wait=False)


def get_scheduler():
    """Get the scheduler instance"""
    return scheduler
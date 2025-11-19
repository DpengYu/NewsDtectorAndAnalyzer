import asyncio
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.scheduler import get_scheduler
from app.db.session import SessionLocal
from app.services.fetcher_service import FetcherService
from app.services.ai_service import AIService
from app.services.push_service import PushService
from app.models.content_item import ContentItem
from app.models.ai_analysis import AIAnalysis
from app.models.task_log import TaskLog, TaskStatus


class ScheduledTasks:
    """Scheduled task manager"""

    def __init__(self):
        self.fetcher_service = None
        self.ai_service = AIService()
        self.push_service = PushService()

    async def start_scheduled_tasks(self):
        """Start all scheduled tasks"""
        scheduler = get_scheduler()

        # Schedule fetch task
        scheduler.add_job(
            func=self.scheduled_fetch,
            trigger="interval",
            minutes=settings.fetch_interval_minutes,
            id="fetch_content",
            name="Fetch content from platforms",
            replace_existing=True
        )

        # Schedule AI analysis task
        scheduler.add_job(
            func=self.scheduled_ai_analysis,
            trigger="interval",
            minutes=30,  # Every 30 minutes
            id="ai_analysis",
            name="Analyze unanalyzed content",
            replace_existing=True
        )

        # Schedule daily digest
        if settings.daily_push_enabled:
            scheduler.add_job(
                func=self.scheduled_daily_digest,
                trigger="cron",
                hour=settings.daily_push_time.split(":")[0],
                minute=settings.daily_push_time.split(":")[1],
                id="daily_digest",
                name="Send daily viral content digest",
                replace_existing=True
            )

        # Schedule data cleanup
        scheduler.add_job(
            func=self.scheduled_cleanup,
            trigger="cron",
            hour=2,  # 2 AM
            minute=0,
            id="data_cleanup",
            name="Clean old data",
            replace_existing=True
        )

        print("Scheduled tasks started successfully")

    async def scheduled_fetch(self):
        """Scheduled task to fetch content from all platforms"""
        db = SessionLocal()
        try:
            task_log = TaskLog(
                task_name="scheduled_fetch",
                status=TaskStatus.RUNNING,
                message="Starting scheduled fetch from all platforms"
            )
            db.add(task_log)
            db.commit()

            start_time = datetime.utcnow()

            # Get fetcher service
            fetcher_service = FetcherService(db)

            # Fetch from all enabled sources
            results = await fetcher_service.fetch_all_sources()

            duration = int((datetime.utcnow() - start_time).total_seconds())

            # Update task log
            task_log.status = TaskStatus.SUCCEEDED
            task_log.message = f"Successfully fetched {results['total_content']} items from {len(results['successful'])} sources"
            task_log.details = f"Failed sources: {len(results['failed'])}"
            task_log.duration_seconds = duration

            db.commit()

        except Exception as e:
            print(f"Scheduled fetch failed: {str(e)}")
            if 'task_log' in locals():
                task_log.status = TaskStatus.FAILED
                task_log.message = f"Scheduled fetch failed: {str(e)}"
                task_log.details = str(e)
                db.commit()

        finally:
            db.close()

    async def scheduled_ai_analysis(self):
        """Scheduled task to analyze content with AI"""
        db = SessionLocal()
        try:
            task_log = TaskLog(
                task_name="scheduled_ai_analysis",
                status=TaskStatus.RUNNING,
                message="Starting scheduled AI analysis"
            )
            db.add(task_log)
            db.commit()

            start_time = datetime.utcnow()

            # Get unanalyzed content
            unanalyzed_content = db.query(ContentItem).outerjoin(AIAnalysis).filter(
                AIAnalysis.content_id.is_(None)
            ).limit(50).all()

            analyzed_count = 0

            for content in unanalyzed_content:
                try:
                    analysis_data = self.ai_service.analyze_content(content)

                    ai_analysis = AIAnalysis(
                        content_id=content.id,
                        score=analysis_data["score"],
                        summary=analysis_data["summary"],
                        reasons=analysis_data["reasons"],
                        sentiment=analysis_data.get("sentiment"),
                        engagement_prediction=analysis_data.get("engagement_prediction"),
                        viral_keywords=analysis_data.get("viral_keywords", [])
                    )

                    db.add(ai_analysis)
                    analyzed_count += 1

                except Exception as e:
                    print(f"Failed to analyze content {content.id}: {str(e)}")
                    continue

            duration = int((datetime.utcnow() - start_time).total_seconds())

            task_log.status = TaskStatus.SUCCEEDED
            task_log.message = f"Successfully analyzed {analyzed_count} content items"
            task_log.duration_seconds = duration

            db.commit()

        except Exception as e:
            print(f"Scheduled AI analysis failed: {str(e)}")
            if 'task_log' in locals():
                task_log.status = TaskStatus.FAILED
                task_log.message = f"Scheduled AI analysis failed: {str(e)}"
                task_log.details = str(e)
                db.commit()

        finally:
            db.close()

    async def scheduled_daily_digest(self):
        """Scheduled task to send daily digest"""
        db = SessionLocal()
        try:
            task_log = TaskLog(
                task_name="scheduled_daily_digest",
                status=TaskStatus.RUNNING,
                message="Starting scheduled daily digest"
            )
            db.add(task_log)
            db.commit()

            start_time = datetime.utcnow()

            # Get high viral content from last 24 hours
            yesterday = datetime.utcnow() - timedelta(hours=24)

            high_viral_content = db.query(AIAnalysis).join(ContentItem).filter(
                AIAnalysis.score >= 0.7,
                ContentItem.fetch_time >= yesterday
            ).order_by(AIAnalysis.score.desc()).limit(20).all()

            if high_viral_content:
                # Prepare content for email
                email_contents = []
                for analysis in high_viral_content:
                    content_item = analysis.content
                    email_contents.append({
                        "title": content_item.title,
                        "url": content_item.url,
                        "platform": content_item.platform,
                        "author": content_item.author,
                        "score": analysis.score,
                        "summary": analysis.summary,
                        "reasons": analysis.reasons,
                        "cover_url": content_item.cover_url
                    })

                # Send to admin email (in a real app, this would be configurable)
                if self.push_service._is_configured() and settings.email_from:
                    success = self.push_service.send_daily_digest(
                        recipient_email=settings.email_from,
                        viral_contents=email_contents
                    )

                    if success:
                        message = f"Daily digest sent with {len(email_contents)} items"
                    else:
                        message = "Failed to send daily digest"
                else:
                    message = "Email service not configured"

            else:
                message = "No high viral content found in the last 24 hours"

            duration = int((datetime.utcnow() - start_time).total_seconds())

            task_log.status = TaskStatus.SUCCEEDED
            task_log.message = message
            task_log.duration_seconds = duration

            db.commit()

        except Exception as e:
            print(f"Scheduled daily digest failed: {str(e)}")
            if 'task_log' in locals():
                task_log.status = TaskStatus.FAILED
                task_log.message = f"Scheduled daily digest failed: {str(e)}"
                task_log.details = str(e)
                db.commit()

        finally:
            db.close()

    async def scheduled_cleanup(self):
        """Scheduled task to clean old data"""
        db = SessionLocal()
        try:
            task_log = TaskLog(
                task_name="scheduled_cleanup",
                status=TaskStatus.RUNNING,
                message="Starting scheduled data cleanup"
            )
            db.add(task_log)
            db.commit()

            start_time = datetime.utcnow()
            cutoff_date = datetime.utcnow() - timedelta(days=settings.data_retention_days)

            # Delete old AI analyses
            old_analyses = db.query(AIAnalysis).join(ContentItem).filter(
                ContentItem.fetch_time < cutoff_date
            ).all()

            deleted_analyses = 0
            for analysis in old_analyses:
                db.delete(analysis)
                deleted_analyses += 1

            # Delete old content items
            old_content = db.query(ContentItem).filter(
                ContentItem.fetch_time < cutoff_date
            ).all()

            deleted_content = 0
            for content in old_content:
                db.delete(content)
                deleted_content += 1

            duration = int((datetime.utcnow() - start_time).total_seconds())

            task_log.status = TaskStatus.SUCCEEDED
            task_log.message = f"Cleaned {deleted_content} content items and {deleted_analyses} analyses older than {settings.data_retention_days} days"
            task_log.duration_seconds = duration

            db.commit()

        except Exception as e:
            print(f"Scheduled cleanup failed: {str(e)}")
            if 'task_log' in locals():
                task_log.status = TaskStatus.FAILED
                task_log.message = f"Scheduled cleanup failed: {str(e)}"
                task_log.details = str(e)
                db.commit()

        finally:
            db.close()


# Global instance
scheduled_tasks = ScheduledTasks()


async def start_scheduler():
    """Initialize and start the scheduler with all tasks"""
    from app.core.scheduler import start_scheduler as start_core_scheduler

    # Start core scheduler
    await start_core_scheduler()

    # Start scheduled tasks
    await scheduled_tasks.start_scheduled_tasks()
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime
from app.models.platform_source import PlatformSource, Platform
from app.models.content_item import ContentItem
from app.models.task_log import TaskLog, TaskStatus
from app.services.fetcher_youtube import YouTubeFetcher
from app.services.fetcher_reddit import RedditFetcher
from app.services.fetcher_weibo import WeiboFetcher
from app.services.fetcher_douyin import DouyinFetcher
from app.services.fetcher_wechat_video import WeChatVideoFetcher


class FetcherService:
    """Unified fetcher service for all platforms"""

    def __init__(self, db: Session):
        self.db = db
        self.fetchers = self._init_fetchers()

    def _init_fetchers(self) -> Dict[Platform, Any]:
        """Initialize all platform fetchers"""
        # In a real implementation, API keys would come from environment variables or configuration
        return {
            Platform.YOUTUBE: YouTubeFetcher(),
            Platform.REDDIT: RedditFetcher(),
            Platform.WEIBO: WeiboFetcher(),
            Platform.DOUYIN: DouyinFetcher(),
            Platform.WECHAT: WeChatVideoFetcher(),
        }

    def get_fetcher(self, platform: Platform):
        """Get fetcher for a specific platform"""
        return self.fetchers.get(platform)

    async def fetch_from_source(self, source: PlatformSource) -> List[ContentItem]:
        """Fetch content from a single platform source"""
        fetcher = self.get_fetcher(source.platform)
        if not fetcher:
            raise ValueError(f"Unsupported platform: {source.platform}")

        # Get existing URLs to avoid duplicates
        existing_urls = {
            item.url for item in self.db.query(ContentItem.url).filter(
                ContentItem.platform == source.platform.value
            ).all()
        }

        # Fetch new content
        content_items = await fetcher.create_content_items(
            keyword=source.keyword,
            limit=50,  # Default limit
            existing_urls=existing_urls
        )

        # Save to database
        for item in content_items:
            self.db.add(item)

        self.db.commit()
        return content_items

    async def fetch_all_sources(self, source_ids: List[int] = None) -> Dict[str, Any]:
        """Fetch from all enabled sources or specific sources"""
        if source_ids:
            sources = self.db.query(PlatformSource).filter(
                PlatformSource.id.in_(source_ids),
                PlatformSource.enabled == True
            ).all()
        else:
            sources = self.db.query(PlatformSource).filter(
                PlatformSource.enabled == True
            ).all()

        results = {
            "total_sources": len(sources),
            "successful": [],
            "failed": [],
            "total_content": 0
        }

        for source in sources:
            task_log = TaskLog(
                task_name=f"fetch_{source.platform.value}_{source.keyword}",
                status=TaskStatus.RUNNING,
                message=f"Fetching from {source.platform.value} for keyword: {source.keyword}"
            )
            self.db.add(task_log)
            self.db.commit()

            start_time = datetime.utcnow()

            try:
                content_items = await self.fetch_from_source(source)
                duration = int((datetime.utcnow() - start_time).total_seconds())

                # Update task log
                task_log.status = TaskStatus.SUCCEEDED
                task_log.message = f"Successfully fetched {len(content_items)} items"
                task_log.duration_seconds = duration

                results["successful"].append({
                    "source_id": source.id,
                    "platform": source.platform.value,
                    "keyword": source.keyword,
                    "items_count": len(content_items)
                })
                results["total_content"] += len(content_items)

            except Exception as e:
                duration = int((datetime.utcnow() - start_time).total_seconds())
                task_log.status = TaskStatus.FAILED
                task_log.message = f"Fetch failed: {str(e)}"
                task_log.details = str(e)
                task_log.duration_seconds = duration

                results["failed"].append({
                    "source_id": source.id,
                    "platform": source.platform.value,
                    "keyword": source.keyword,
                    "error": str(e)
                })

            self.db.commit()

        return results

    def get_supported_platforms(self) -> List[Dict[str, Any]]:
        """Get list of supported platforms"""
        return [
            {"platform": platform.value, "name": platform.value.capitalize()}
            for platform in Platform
        ]
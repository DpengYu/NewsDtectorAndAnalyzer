from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.models.content_item import ContentItem


class BaseFetcher(ABC):
    """Base class for all platform fetchers"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key

    @abstractmethod
    async def fetch_latest(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch latest content based on keyword
        Returns list of content data dictionaries
        """
        pass

    @abstractmethod
    def get_platform_name(self) -> str:
        """Return the platform name"""
        pass

    def clean_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and normalize raw data"""
        return {
            "title": raw_data.get("title", "").strip(),
            "url": raw_data.get("url", ""),
            "author": raw_data.get("author", ""),
            "cover_url": raw_data.get("cover_url", ""),
            "content": raw_data.get("content", ""),
            "publish_time": raw_data.get("publish_time"),
            "raw_data": raw_data
        }

    async def create_content_items(
        self,
        keyword: str,
        limit: int,
        existing_urls: set = None
    ) -> List[ContentItem]:
        """Fetch and create ContentItem objects"""
        if existing_urls is None:
            existing_urls = set()

        raw_data = await self.fetch_latest(keyword, limit)
        content_items = []

        for data in raw_data:
            if data.get("url") and data["url"] not in existing_urls:
                cleaned_data = self.clean_data(data)
                content_item = ContentItem(
                    platform=self.get_platform_name(),
                    **cleaned_data
                )
                content_items.append(content_item)

        return content_items
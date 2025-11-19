import httpx
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.services.fetcher_base import BaseFetcher


class WeiboFetcher(BaseFetcher):
    """Weibo data fetcher"""

    def __init__(self, app_key: Optional[str] = None, app_secret: Optional[str] = None):
        super().__init__()
        self.app_key = app_key
        self.app_secret = app_secret
        self.access_token = None

    async def fetch_latest(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch latest Weibo posts based on keyword"""
        if not self.app_key:
            return self._fetch_mock_data(keyword, limit)

        try:
            async with httpx.AsyncClient() as client:
                # In a real implementation, you would:
                # 1. Get access token using OAuth2
                # 2. Use Weibo search API
                # 3. Parse and return results

                # For now, return mock data
                return self._fetch_mock_data(keyword, limit)

        except Exception as e:
            print(f"Weibo API error: {str(e)}")
            return self._fetch_mock_data(keyword, limit)

    def _fetch_mock_data(self, keyword: str, limit: int) -> List[Dict[str, Any]]:
        """Return mock data for development/testing"""
        return [
            {
                "title": f"关于{keyword}的最新微博",
                "url": f"https://weibo.com/status/sample123",
                "author": f"{keyword}_博主",
                "cover_url": "https://wx1.sinaimg.cn/large/sample123.jpg",
                "content": f"这是关于{keyword}的一条微博内容。在实际实现中，这里会包含真实的微博内容和数据。",
                "publish_time": datetime.utcnow(),
                "reposts_count": 100,
                "comments_count": 50,
                "attitudes_count": 200,
                "is_vip": True
            }
            for _ in range(min(limit, 5))
        ]

    def get_platform_name(self) -> str:
        return "weibo"
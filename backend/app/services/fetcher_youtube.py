import httpx
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.services.fetcher_base import BaseFetcher


class YouTubeFetcher(BaseFetcher):
    """YouTube data fetcher using YouTube Data API v3"""

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
        self.base_url = "https://www.googleapis.com/youtube/v3"

    async def fetch_latest(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch latest YouTube videos based on keyword"""
        if not self.api_key:
            return self._fetch_mock_data(keyword, limit)

        try:
            async with httpx.AsyncClient() as client:
                # Search for videos
                search_url = f"{self.base_url}/search"
                search_params = {
                    "part": "snippet",
                    "q": keyword,
                    "type": "video",
                    "maxResults": min(limit, 50),
                    "order": "relevance",
                    "key": self.api_key
                }

                response = await client.get(search_url, params=search_params)
                response.raise_for_status()
                data = response.json()

                videos = []
                for item in data.get("items", []):
                    video_data = await self._get_video_details(
                        client, item["id"]["videoId"]
                    )
                    if video_data:
                        videos.append(video_data)

                return videos

        except Exception as e:
            print(f"YouTube API error: {str(e)}")
            return self._fetch_mock_data(keyword, limit)

    async def _get_video_details(self, client: httpx.AsyncClient, video_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed video information"""
        try:
            details_url = f"{self.base_url}/videos"
            details_params = {
                "part": "snippet,statistics",
                "id": video_id,
                "key": self.api_key
            }

            response = await client.get(details_url, params=details_params)
            response.raise_for_status()
            data = response.json()

            if not data.get("items"):
                return None

            item = data["items"][0]
            snippet = item["snippet"]
            statistics = item.get("statistics", {})

            return {
                "title": snippet["title"],
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "author": snippet["channelTitle"],
                "cover_url": snippet["thumbnails"].get("high", {}).get("url"),
                "content": snippet.get("description", "")[:500],  # Truncate description
                "publish_time": datetime.fromisoformat(snippet["publishedAt"].replace("Z", "+00:00")),
                "view_count": int(statistics.get("viewCount", 0)),
                "like_count": int(statistics.get("likeCount", 0)),
                "comment_count": int(statistics.get("commentCount", 0))
            }

        except Exception as e:
            print(f"Error getting YouTube video details: {str(e)}")
            return None

    def _fetch_mock_data(self, keyword: str, limit: int) -> List[Dict[str, Any]]:
        """Return mock data for development/testing"""
        return [
            {
                "title": f"Sample YouTube video about {keyword}",
                "url": "https://www.youtube.com/watch?v=sample123",
                "author": f"{keyword} Channel",
                "cover_url": "https://img.youtube.com/vi/sample123/hqdefault.jpg",
                "content": f"This is a sample video about {keyword}. In a real implementation, this would contain actual video metadata and content from YouTube.",
                "publish_time": datetime.utcnow(),
                "view_count": 10000,
                "like_count": 500,
                "comment_count": 50
            }
            for _ in range(min(limit, 5))
        ]

    def get_platform_name(self) -> str:
        return "youtube"
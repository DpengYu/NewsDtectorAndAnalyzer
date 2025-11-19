import httpx
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.services.fetcher_base import BaseFetcher


class RedditFetcher(BaseFetcher):
    """Reddit data fetcher using Reddit API"""

    def __init__(self, client_id: Optional[str] = None, client_secret: Optional[str] = None):
        super().__init__()
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://www.reddit.com"
        self.access_token = None

    async def fetch_latest(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch latest Reddit posts based on keyword"""
        if not self.client_id or not self.client_secret:
            return self._fetch_mock_data(keyword, limit)

        try:
            async with httpx.AsyncClient() as client:
                await self._get_access_token(client)

                # Search for posts
                search_url = f"{self.base_url}/r/search.json"
                search_params = {
                    "q": keyword,
                    "sort": "relevance",
                    "t": "day",  # Today's posts
                    "limit": min(limit, 100),
                    "type": "link"
                }

                headers = {
                    "Authorization": f"bearer {self.access_token}",
                    "User-Agent": "NewsDetector/1.0"
                }

                response = await client.get(search_url, params=search_params, headers=headers)
                response.raise_for_status()
                data = response.json()

                posts = []
                for item in data.get("data", {}).get("children", []):
                    post_data = self._parse_post(item["data"])
                    if post_data:
                        posts.append(post_data)

                return posts

        except Exception as e:
            print(f"Reddit API error: {str(e)}")
            return self._fetch_mock_data(keyword, limit)

    async def _get_access_token(self, client: httpx.AsyncClient):
        """Get OAuth access token"""
        if self.access_token:
            return

        auth_url = "https://www.reddit.com/api/v1/access_token"
        auth_data = {
            "grant_type": "client_credentials"
        }
        auth = (self.client_id, self.client_secret)

        response = await client.post(auth_url, data=auth_data, auth=auth)
        response.raise_for_status()
        token_data = response.json()

        self.access_token = token_data["access_token"]

    def _parse_post(self, post_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse Reddit post data"""
        try:
            return {
                "title": post_data["title"],
                "url": post_data.get("url") or f"https://reddit.com{post_data['permalink']}",
                "author": post_data.get("author", "[deleted]"),
                "cover_url": post_data.get("thumbnail") if post_data.get("thumbnail") and post_data["thumbnail"] != "self" else None,
                "content": post_data.get("selftext", "")[:500],
                "publish_time": datetime.fromtimestamp(post_data["created_utc"]),
                "score": post_data.get("score", 0),
                "num_comments": post_data.get("num_comments", 0),
                "subreddit": post_data.get("subreddit"),
                "upvote_ratio": post_data.get("upvote_ratio", 0.0)
            }
        except Exception as e:
            print(f"Error parsing Reddit post: {str(e)}")
            return None

    def _fetch_mock_data(self, keyword: str, limit: int) -> List[Dict[str, Any]]:
        """Return mock data for development/testing"""
        return [
            {
                "title": f"Interesting discussion about {keyword}",
                "url": f"https://reddit.com/r/technology/comments/sample123",
                "author": f"{keyword}_fan",
                "cover_url": None,
                "content": f"This is a sample Reddit post about {keyword}. In a real implementation, this would contain actual Reddit posts and discussions.",
                "publish_time": datetime.utcnow(),
                "score": 1000,
                "num_comments": 150,
                "subreddit": "technology",
                "upvote_ratio": 0.95
            }
            for _ in range(min(limit, 5))
        ]

    def get_platform_name(self) -> str:
        return "reddit"
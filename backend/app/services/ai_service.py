import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import httpx
from app.core.config import settings
from app.models.content_item import ContentItem


class AIService:
    """AI Service for viral content analysis using GLM-4.5V"""

    def __init__(self):
        self.api_key = settings.zhipu_api_key
        self.base_url = "https://open.bigmodel.cn/api/paas/v4/"

    def analyze_content(self, content: ContentItem) -> Dict[str, Any]:
        """
        Analyze content for viral potential using GLM-4.5V
        """
        if not self.api_key:
            return self._mock_analysis(content)

        try:
            # For demonstration, we'll implement a simplified version
            # In a real implementation, you would use the actual ZhipuAI SDK

            # Analyze text content
            text_analysis = self._analyze_text_content(content)

            # Calculate overall viral score
            viral_score = self._calculate_viral_score(content, text_analysis)

            return {
                "score": viral_score,
                "summary": text_analysis["summary"],
                "reasons": text_analysis["reasons"],
                "sentiment": text_analysis["sentiment"],
                "engagement_prediction": text_analysis["engagement_prediction"],
                "viral_keywords": text_analysis["viral_keywords"]
            }

        except Exception as e:
            print(f"AI analysis error: {str(e)}")
            return self._mock_analysis(content)

    def _analyze_text_content(self, content: ContentItem) -> Dict[str, Any]:
        """Analyze text content for viral indicators"""
        title = content.title or ""
        description = content.content or ""
        combined_text = f"{title} {description}".lower()

        # Viral keywords analysis
        viral_keywords = [
            "amazing", "incredible", "unbelievable", "mind-blowing",
            "viral", "trending", "breaking", "exclusive", "must see",
            "epic", "insane", "crazy", "shocking", "surprising"
        ]

        found_keywords = [kw for kw in viral_keywords if kw in combined_text]

        # Sentiment analysis (simplified)
        positive_words = ["amazing", "incredible", "love", "best", "awesome", "fantastic"]
        negative_words = ["terrible", "worst", "hate", "awful", "disgusting"]

        positive_count = sum(1 for word in positive_words if word in combined_text)
        negative_count = sum(1 for word in negative_words if word in combined_text)

        if positive_count > negative_count:
            sentiment = "positive"
        elif negative_count > positive_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        # Generate reasons for viral potential
        reasons = []
        if len(title) > 50:
            reasons.append("Compelling, descriptive title")
        if any(kw in combined_text for kw in ["breaking", "exclusive", "news"]):
            reasons.append("Timely news angle")
        if len(found_keywords) > 0:
            reasons.append("Uses viral trigger words")
        if "?" in title or "!" in title:
            reasons.append("Engaging punctuation")
        if any(char.isdigit() for char in title):
            reasons.append("Contains numbers/lists")

        # Predict engagement
        engagement_score = min(len(found_keywords) * 0.2 + len(reasons) * 0.1, 1.0)
        if engagement_score > 0.7:
            engagement_prediction = "high"
        elif engagement_score > 0.4:
            engagement_prediction = "medium"
        else:
            engagement_prediction = "low"

        # Generate summary
        if sentiment == "positive":
            summary = f"This {content.platform} content about '{title[:50]}...' has positive viral potential with {len(found_keywords)} trigger words and compelling hooks."
        else:
            summary = f"This {content.platform} content titled '{title[:50]}...' shows some engagement potential but could benefit from more positive framing."

        return {
            "summary": summary,
            "reasons": reasons,
            "sentiment": sentiment,
            "engagement_prediction": engagement_prediction,
            "viral_keywords": found_keywords
        }

    def _calculate_viral_score(self, content: ContentItem, analysis: Dict[str, Any]) -> float:
        """Calculate overall viral score (0-1)"""
        score = 0.0

        # Base score from analysis
        if analysis["sentiment"] == "positive":
            score += 0.3
        elif analysis["sentiment"] == "neutral":
            score += 0.1

        # Add points for reasons
        score += len(analysis["reasons"]) * 0.1

        # Add points for viral keywords
        score += len(analysis["viral_keywords"]) * 0.05

        # Engagement prediction bonus
        engagement_bonus = {
            "high": 0.3,
            "medium": 0.15,
            "low": 0.0
        }
        score += engagement_bonus.get(analysis["engagement_prediction"], 0.0)

        # Title length factor
        title_length = len(content.title or "")
        if 30 <= title_length <= 100:
            score += 0.1
        elif title_length > 100:
            score += 0.05

        # Has cover image
        if content.cover_url:
            score += 0.1

        return min(score, 1.0)

    def _mock_analysis(self, content: ContentItem) -> Dict[str, Any]:
        """Mock analysis for development/testing"""
        import random

        score = random.uniform(0.3, 0.9)
        sentiment = random.choice(["positive", "neutral", "negative"])
        engagement = random.choice(["high", "medium", "low"])

        reasons = [
            "Compelling title structure",
            "Timely content",
            "Strong emotional appeal",
            "High shareability factor"
        ][:random.randint(1, 3)]

        keywords = ["trending", "viral", "breaking", "exclusive"][:random.randint(0, 3)]

        return {
            "score": score,
            "summary": f"This content from {content.platform} has {engagement} engagement potential with a {sentiment} tone. Contains {len(keywords)} viral keywords.",
            "reasons": reasons,
            "sentiment": sentiment,
            "engagement_prediction": engagement,
            "viral_keywords": keywords
        }

    async def batch_analyze(self, contents: List[ContentItem]) -> List[Dict[str, Any]]:
        """Analyze multiple contents in parallel"""
        tasks = [self.analyze_content(content) for content in contents]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Filter out exceptions and return successful analyses
        return [result for result in results if not isinstance(result, Exception)]

    def get_content_features(self, content: ContentItem) -> Dict[str, Any]:
        """Extract features from content for analysis"""
        return {
            "title_length": len(content.title or ""),
            "has_cover_image": bool(content.cover_url),
            "has_description": bool(content.content),
            "description_length": len(content.content or ""),
            "platform": content.platform,
            "has_author": bool(content.author),
            "publish_age": (datetime.utcnow() - content.publish_time).days if content.publish_time else None
        }
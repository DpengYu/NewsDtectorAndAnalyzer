import pytest
from unittest.mock import Mock, patch
from app.services.ai_service import AIService
from app.services.push_service import PushService
from app.models.content_item import ContentItem
from datetime import datetime


@pytest.fixture
def mock_content():
    """Mock content item for testing"""
    content = ContentItem(
        platform="youtube",
        title="Amazing AI Technology Breakthrough 2024",
        url="https://youtube.com/watch?v=test123",
        author="TechChannel",
        cover_url="https://img.youtube.com/vi/test123/hqdefault.jpg",
        content="This is an amazing video about the latest AI technology breakthroughs...",
        publish_time=datetime.utcnow()
    )
    content.id = 1
    return content


@pytest.fixture
def ai_service():
    """AI service fixture"""
    with patch('app.services.ai_service.settings'):
        return AIService()


@pytest.fixture
def push_service():
    """Push service fixture"""
    with patch('app.services.push_service.settings'):
        return PushService()


def test_ai_service_analyze_content_mock(ai_service, mock_content):
    """Test AI service content analysis with mock"""
    result = ai_service.analyze_content(mock_content)

    assert isinstance(result, dict)
    assert "score" in result
    assert "summary" in result
    assert "reasons" in result
    assert "sentiment" in result
    assert "engagement_prediction" in result

    assert 0 <= result["score"] <= 1
    assert isinstance(result["reasons"], list)
    assert result["sentiment"] in ["positive", "neutral", "negative"]


def test_ai_service_calculate_viral_score(ai_service, mock_content):
    """Test viral score calculation"""
    analysis = {
        "sentiment": "positive",
        "reasons": ["Compelling title", "Timely content"],
        "viral_keywords": ["amazing", "breakthrough"],
        "engagement_prediction": "high"
    }

    score = ai_service._calculate_viral_score(mock_content, analysis)
    assert 0 <= score <= 1
    assert score > 0.5  # Should be high score for this mock data


def test_ai_service_content_features(ai_service, mock_content):
    """Test content feature extraction"""
    features = ai_service.get_content_features(mock_content)

    assert features["title_length"] == len(mock_content.title)
    assert features["has_cover_image"] is True
    assert features["has_description"] is True
    assert features["platform"] == "youtube"


def test_push_service_not_configured(push_service):
    """Test push service when not configured"""
    # Mock the _is_configured method to return False
    push_service._is_configured = Mock(return_value=False)

    result = push_service.send_daily_digest("test@example.com", [])
    assert result is False

    result = push_service.send_alert("test@example.com", {})
    assert result is False

    result = push_service.test_connection()
    assert result is False


def test_push_service_generate_daily_digest_html(push_service):
    """Test daily digest HTML generation"""
    viral_contents = [
        {
            "title": "Test Video",
            "url": "https://youtube.com/watch?v=test",
            "platform": "youtube",
            "author": "TestChannel",
            "score": 0.85,
            "summary": "This is a test video with high viral potential",
            "reasons": ["Compelling title", "Good timing"],
            "cover_url": "https://example.com/image.jpg"
        }
    ]

    html = push_service._generate_daily_digest_html(viral_contents)
    assert "Test Video" in html
    assert "0.85" in html
    assert "youtube" in html
    assert "https://youtube.com/watch?v=test" in html


def test_push_service_generate_alert_html(push_service):
    """Test alert HTML generation"""
    content = {
        "title": "High Viral Alert",
        "url": "https://example.com",
        "platform": "reddit",
        "score": 0.92,
        "summary": "This content has very high viral potential"
    }

    html = push_service._generate_alert_html(content)
    assert "High Viral Alert" in html
    assert "0.92" in html
    assert "REDDIT" in html
    assert "https://example.com" in html


def test_push_service_generate_text_content(push_service):
    """Test text content generation"""
    viral_contents = [
        {
            "title": "Test Content",
            "url": "https://example.com",
            "platform": "weibo",
            "score": 0.78,
            "summary": "Test summary",
            "reasons": ["Good content"],
            "author": "TestUser"
        }
    ]

    text = push_service._generate_daily_digest_text(viral_contents)
    assert "Test Content" in text
    assert "0.78" in text
    assert "WEIBO" in text
    assert "https://example.com" in text
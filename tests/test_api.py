import pytest
import asyncio
from httpx import AsyncClient
from app.main import app


@pytest.fixture
async def client():
    """Test client fixture"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test health check endpoint"""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    """Test user registration"""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["is_active"] is True


@pytest.mark.asyncio
async def test_login_user(client: AsyncClient):
    """Test user login"""
    # First register user
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "login@example.com",
            "password": "testpassword123"
        }
    )

    # Then login
    response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "login@example.com",
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_create_platform_source(client: AsyncClient):
    """Test creating platform source"""
    # First register and login
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "platform@example.com",
            "password": "testpassword123"
        }
    )

    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "platform@example.com",
            "password": "testpassword123"
        }
    )
    token = login_response.json()["access_token"]

    # Create platform source
    response = await client.post(
        "/api/v1/platforms/",
        json={
            "platform": "youtube",
            "keyword": "AI technology",
            "enabled": True
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "youtube"
    assert data["keyword"] == "AI technology"
    assert data["enabled"] is True


@pytest.mark.asyncio
async def test_get_platforms(client: AsyncClient):
    """Test getting platform sources"""
    # First register and login
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "getplatforms@example.com",
            "password": "testpassword123"
        }
    )

    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "getplatforms@example.com",
            "password": "testpassword123"
        }
    )
    token = login_response.json()["access_token"]

    # Get platforms
    response = await client.get(
        "/api/v1/platforms/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient):
    """Test unauthorized access to protected endpoints"""
    response = await client.get("/api/v1/platforms/")
    assert response.status_code == 401

    response = await client.get("/api/v1/contents/")
    assert response.status_code == 401

    response = await client.get("/api/v1/tasks/logs")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_content_stats(client: AsyncClient):
    """Test content statistics endpoint"""
    # First register and login
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "stats@example.com",
            "password": "testpassword123"
        }
    )

    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "stats@example.com",
            "password": "testpassword123"
        }
    )
    token = login_response.json()["access_token"]

    # Get content stats
    response = await client.get(
        "/api/v1/contents/stats/overview",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "today_content" in data
    assert "total_content" in data
    assert "platform_stats" in data
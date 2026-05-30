import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """Test successful user registration."""
    response = await client.post("/api/auth/register", json={
        "email": "new@f1ultra.com",
        "password": "securepassword123",
        "name": "New User",
        "team": "Red Bull Racing"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["user"]["email"] == "new@f1ultra.com"
    assert data["user"]["name"] == "New User"
    assert "access_token" in data["tokens"]
    assert "refresh_token" in data["tokens"]


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, test_user):
    """Test registration with duplicate email."""
    response = await client.post("/api/auth/register", json={
        "email": "test@f1ultra.com",  # Same as test_user
        "password": "securepassword123",
        "name": "Another User"
    })
    
    assert response.status_code == 409
    data = response.json()
    assert data["success"] is False


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user):
    """Test successful login."""
    response = await client.post("/api/auth/login", json={
        "email": "test@f1ultra.com",
        "password": "testpassword123"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["user"]["email"] == "test@f1ultra.com"
    assert "access_token" in data["tokens"]


@pytest.mark.asyncio
async def test_login_invalid_password(client: AsyncClient, test_user):
    """Test login with wrong password."""
    response = await client.post("/api/auth/login", json={
        "email": "test@f1ultra.com",
        "password": "wrongpassword"
    })
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_authenticated(client: AsyncClient, test_user):
    """Test getting current user with valid token."""
    # First login
    login_response = await client.post("/api/auth/login", json={
        "email": "test@f1ultra.com",
        "password": "testpassword123"
    })
    token = login_response.json()["tokens"]["access_token"]
    
    # Get me
    response = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@f1ultra.com"


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client: AsyncClient):
    """Test getting current user without token."""
    response = await client.get("/api/auth/me")
    
    assert response.status_code == 401

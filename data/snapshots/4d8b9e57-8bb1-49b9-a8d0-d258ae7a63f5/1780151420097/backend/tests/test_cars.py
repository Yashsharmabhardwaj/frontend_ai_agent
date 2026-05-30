import pytest
from httpx import AsyncClient
import uuid


@pytest.mark.asyncio
async def test_list_cars_empty(client: AsyncClient):
    """Test listing cars when empty."""
    response = await client.get("/api/cars/")
    
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_list_cars_with_data(client: AsyncClient, db_session):
    """Test listing cars with data."""
    from app.models.car import F1Car
    
    car = F1Car(
        name="RB20",
        team="Red Bull Racing",
        model_year=2024,
        engine="Honda RBPT",
        horsepower=1050,
        top_speed_kmh=370,
        weight_kg=798,
        aerodynamics_score=9.8,
        downforce_kg=4500,
        zero_to_100_ms=2200,
        primary_color="#0000FF",
        secondary_color="#FF0000"
    )
    db_session.add(car)
    await db_session.commit()
    
    response = await client.get("/api/cars/")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "RB20"
    assert data["items"][0]["team"] == "Red Bull Racing"


@pytest.mark.asyncio
async def test_get_car_by_id(client: AsyncClient, db_session):
    """Test getting single car."""
    from app.models.car import F1Car
    
    car = F1Car(
        name="W15",
        team="Mercedes-AMG",
        model_year=2024,
        engine="Mercedes-AMG F1 M15",
        horsepower=1040,
        top_speed_kmh=365,
        weight_kg=798,
        aerodynamics_score=9.6,
        downforce_kg=4400,
        zero_to_100_ms=2250
    )
    db_session.add(car)
    await db_session.commit()
    await db_session.refresh(car)
    
    response = await client.get(f"/api/cars/{car.id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "W15"
    assert data["team"] == "Mercedes-AMG"


@pytest.mark.asyncio
async def test_get_car_not_found(client: AsyncClient):
    """Test getting non-existent car."""
    response = await client.get(f"/api/cars/{uuid.uuid4()}")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_car_admin(client: AsyncClient, admin_user, db_session):
    """Test creating car as admin."""
    # Login as admin
    login_response = await client.post("/api/auth/login", json={
        "email": "admin@f1ultra.com",
        "password": "adminpassword123"
    })
    token = login_response.json()["tokens"]["access_token"]
    
    response = await client.post(
        "/api/cars/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "SF-24",
            "team": "Scuderia Ferrari",
            "model_year": 2024,
            "engine": "Ferrari 066/12",
            "horsepower": 1030,
            "top_speed_kmh": 360,
            "weight_kg": 798,
            "aerodynamics_score": 9.5,
            "downforce_kg": 4350,
            "zero_to_100_ms": 2300
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "SF-24"


@pytest.mark.asyncio
async def test_create_car_unauthorized(client: AsyncClient, test_user):
    """Test creating car as regular user."""
    # Login as regular user
    login_response = await client.post("/api/auth/login", json={
        "email": "test@f1ultra.com",
        "password": "testpassword123"
    })
    token = login_response.json()["tokens"]["access_token"]
    
    response = await client.post(
        "/api/cars/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Illegal Car",
            "team": "Unknown",
            "model_year": 2024,
            "engine": "Unknown",
            "horsepower": 1000,
            "top_speed_kmh": 350,
            "weight_kg": 798,
            "aerodynamics_score": 8.0,
            "downforce_kg": 4000,
            "zero_to_100_ms": 2500
        }
    )
    
    assert response.status_code == 403

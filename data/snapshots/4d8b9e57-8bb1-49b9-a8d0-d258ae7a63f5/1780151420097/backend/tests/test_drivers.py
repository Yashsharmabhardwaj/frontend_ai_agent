import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_drivers(client: AsyncClient, db_session):
    """Test listing drivers."""
    from app.models.driver import Driver
    
    driver = Driver(
        name="Max Verstappen",
        number=1,
        team="Red Bull Racing",
        nationality="Dutch",
        championships=3,
        race_wins=54
    )
    db_session.add(driver)
    await db_session.commit()
    
    response = await client.get("/api/drivers/")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Max Verstappen"
    assert data["items"][0]["number"] == 1


@pytest.mark.asyncio
async def test_get_driver_stats(client: AsyncClient, db_session):
    """Test getting driver stats."""
    from app.models.driver import Driver
    
    driver = Driver(
        name="Lewis Hamilton",
        number=44,
        team="Mercedes-AMG",
        nationality="British",
        championships=7,
        race_wins=103,
        podiums=197,
        pole_positions=104,
        fastest_laps=65
    )
    db_session.add(driver)
    await db_session.commit()
    await db_session.refresh(driver)
    
    response = await client.get(f"/api/drivers/{driver.id}/stats")
    
    assert response.status_code == 200
    data = response.json()
    assert data["championships"] == 7
    assert data["race_wins"] == 103

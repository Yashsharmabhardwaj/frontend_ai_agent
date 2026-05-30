from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_

from app.core.database import get_db
from app.core.exceptions import ResourceNotFoundError
from app.models.race import Race, RaceResult
from app.models.driver import Driver
from app.schemas.race import (
    RaceCreate, RaceUpdate, RaceResponse, RaceResultCreate,
    RaceResultResponse, RaceSchedule
)
from app.schemas.common import PaginatedResponse, APIResponse
from app.services.auth import get_current_active_user, get_current_superuser

router = APIRouter(prefix="/api/races", tags=["Races"])


@router.get("/", response_model=PaginatedResponse[RaceResponse])
async def list_races(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    season: Optional[int] = Query(None),
    status: Optional[str] = Query(None, enum=["upcoming", "live", "completed", "cancelled"]),
    db: AsyncSession = Depends(get_db)
):
    """
    List F1 races with filtering.
    
    Filter by season year and status. Returns chronological order.
    """
    query = select(Race)
    
    if season:
        query = query.where(Race.season_year == season)
    if status:
        query = query.where(Race.status == status)
    
    query = query.order_by(Race.date)
    
    # Count
    count_result = await db.execute(query)
    total = len(count_result.scalars().all())
    
    # Paginate
    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    races = result.scalars().all()
    
    # Enhance with lap record holder name
    race_responses = []
    for race in races:
        race_dict = RaceResponse.model_validate(race).model_dump()
        if race.lap_record_holder:
            race_dict["lap_record_holder_name"] = race.lap_record_holder.name
        race_responses.append(RaceResponse(**race_dict))
    
    return PaginatedResponse(
        items=race_responses,
        total=total,
        page=page,
        limit=limit,
        pages=max(1, (total + limit - 1) // limit)
    )


@router.get("/schedule", response_model=RaceSchedule)
async def get_race_schedule(
    db: AsyncSession = Depends(get_db)
):
    """
    Get current race schedule.
    
    Returns next upcoming race and list of remaining races.
    """
    now = datetime.utcnow()
    
    # Get current season
    current_season = now.year
    
    # Find next race
    next_race_query = (
        select(Race)
        .where(and_(Race.season_year == current_season, Race.date >= now))
        .order_by(Race.date)
        .limit(1)
    )
    next_result = await db.execute(next_race_query)
    next_race = next_result.scalar_one_or_none()
    
    # Get upcoming races
    upcoming_query = (
        select(Race)
        .where(and_(Race.season_year == current_season, Race.date >= now))
        .order_by(Race.date)
    )
    upcoming_result = await db.execute(upcoming_query)
    upcoming = upcoming_result.scalars().all()
    
    # Get total rounds
    total_query = select(Race).where(Race.season_year == current_season)
    total_result = await db.execute(total_query)
    total_rounds = len(total_result.scalars().all())
    
    # Get current round
    completed_query = (
        select(Race)
        .where(and_(Race.season_year == current_season, Race.status == "completed"))
    )
    completed_result = await db.execute(completed_query)
    current_round = len(completed_result.scalars().all())
    
    return RaceSchedule(
        current_round=current_round,
        total_rounds=total_rounds,
        next_race=RaceResponse.model_validate(next_race) if next_race else None,
        upcoming_races=[RaceResponse.model_validate(r) for r in upcoming]
    )


@router.get("/live", response_model=APIResponse[RaceResponse])
async def get_live_race(
    db: AsyncSession = Depends(get_db)
):
    """
    Get currently live race if any.
    """
    query = select(Race).where(Race.status == "live")
    result = await db.execute(query)
    race = result.scalar_one_or_none()
    
    if not race:
        return APIResponse(data=None, message="No race currently live")
    
    return APIResponse(data=RaceResponse.model_validate(race))


@router.get("/{race_id}", response_model=RaceResponse)
async def get_race(
    race_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get single race by ID.
    """
    from uuid import UUID
    result = await db.execute(
        select(Race).where(Race.id == UUID(race_id))
    )
    race = result.scalar_one_or_none()
    
    if not race:
        raise ResourceNotFoundError("Race not found")
    
    race_dict = RaceResponse.model_validate(race).model_dump()
    if race.lap_record_holder:
        race_dict["lap_record_holder_name"] = race.lap_record_holder.name
    
    return RaceResponse(**race_dict)


@router.get("/{race_id}/results", response_model=PaginatedResponse[RaceResultResponse])
async def get_race_results(
    race_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get results for a race.
    """
    from uuid import UUID
    
    # Verify race exists
    race_result = await db.execute(select(Race).where(Race.id == UUID(race_id)))
    if not race_result.scalar_one_or_none():
        raise ResourceNotFoundError("Race not found")
    
    # Get results with driver info
    query = (
        select(RaceResult, Driver)
        .join(Driver, RaceResult.driver_id == Driver.id)
        .where(RaceResult.race_id == UUID(race_id))
        .order_by(RaceResult.position)
    )
    result = await db.execute(query)
    rows = result.all()
    
    results = []
    for race_result, driver in rows:
        result_dict = RaceResultResponse.model_validate(race_result).model_dump()
        result_dict["driver_name"] = driver.name
        result_dict["driver_number"] = driver.number
        result_dict["team"] = driver.team
        results.append(RaceResultResponse(**result_dict))
    
    return PaginatedResponse(
        items=results,
        total=len(results),
        page=1,
        limit=len(results),
        pages=1
    )


@router.post("/", response_model=RaceResponse, status_code=status.HTTP_201_CREATED)
async def create_race(
    data: RaceCreate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new race (admin only).
    """
    race = Race(**data.model_dump())
    db.add(race)
    await db.commit()
    await db.refresh(race)
    
    return RaceResponse.model_validate(race)


@router.patch("/{race_id}", response_model=RaceResponse)
async def update_race(
    race_id: str,
    data: RaceUpdate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Update race details (admin only).
    """
    from uuid import UUID
    result = await db.execute(select(Race).where(Race.id == UUID(race_id)))
    race = result.scalar_one_or_none()
    
    if not race:
        raise ResourceNotFoundError("Race not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(race, field, value)
    
    await db.commit()
    await db.refresh(race)
    
    return RaceResponse.model_validate(race)


@router.post("/{race_id}/results", response_model=RaceResultResponse, status_code=status.HTTP_201_CREATED)
async def add_race_result(
    race_id: str,
    data: RaceResultCreate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Add result for a driver in race (admin only).
    """
    from uuid import UUID
    
    # Verify race exists
    race_result = await db.execute(select(Race).where(Race.id == UUID(race_id)))
    if not race_result.scalar_one_or_none():
        raise ResourceNotFoundError("Race not found")
    
    result = RaceResult(**data.model_dump())
    db.add(result)
    await db.commit()
    await db.refresh(result)
    
    # Get driver info
    driver_result = await db.execute(select(Driver).where(Driver.id == result.driver_id))
    driver = driver_result.scalar_one_or_none()
    
    result_dict = RaceResultResponse.model_validate(result).model_dump()
    if driver:
        result_dict["driver_name"] = driver.name
        result_dict["driver_number"] = driver.number
        result_dict["team"] = driver.team
    
    return RaceResultResponse(**result_dict)

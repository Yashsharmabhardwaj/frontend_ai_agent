from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_

from app.core.database import get_db
from app.core.exceptions import ResourceNotFoundError
from app.models.telemetry import TelemetryData
from app.schemas.telemetry import (
    TelemetryCreate, TelemetryResponse, LiveTiming,
    TelemetryDashboard
)
from app.schemas.common import PaginatedResponse, APIResponse
from app.services.auth import get_current_active_user, get_current_superuser

router = APIRouter(prefix="/api/telemetry", tags=["Telemetry"])


@router.get("/live", response_model=APIResponse[list[LiveTiming]])
async def get_live_timing(
    race_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current live timing data.
    
    Returns real-time positions and lap times for active race.
    """
    from uuid import UUID
    
    # Get latest telemetry for each driver
    # This is a simplified version - real implementation would be more complex
    query = select(TelemetryData)
    
    if race_id:
        query = query.where(TelemetryData.race_id == UUID(race_id))
    
    query = query.order_by(desc(TelemetryData.timestamp)).limit(100)
    result = await db.execute(query)
    telemetry = result.scalars().all()
    
    # Group by driver, get latest
    driver_latest = {}
    for t in telemetry:
        if t.driver_id not in driver_latest:
            driver_latest[t.driver_id] = t
    
    # Convert to LiveTiming (simplified)
    timing_data = []
    for i, (driver_id, telem) in enumerate(driver_latest.items(), 1):
        timing_data.append(LiveTiming(
            race_id=telem.race_id,
            driver_id=driver_id,
            driver_name=f"Driver {driver_id}",  # Would join with Driver table
            position=i,  # Would calculate from actual timing
            lap_time=None,
            gap_to_leader=None,
            interval=None,
            tire=telem.tire_compound,
            drs=telem.drs_active
        ))
    
    return APIResponse(data=timing_data)


@router.get("/race/{race_id}/driver/{driver_id}", response_model=TelemetryDashboard)
async def get_driver_telemetry(
    race_id: str,
    driver_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get telemetry dashboard for specific driver in race.
    
    Returns lap times, sector times, speed history, and car data.
    """
    from uuid import UUID
    
    query = (
        select(TelemetryData)
        .where(and_(
            TelemetryData.race_id == UUID(race_id),
            TelemetryData.driver_id == UUID(driver_id)
        ))
        .order_by(TelemetryData.lap_number)
    )
    result = await db.execute(query)
    telemetry = result.scalars().all()
    
    if not telemetry:
        raise ResourceNotFoundError("No telemetry data found")
    
    latest = telemetry[-1]
    
    # Calculate best lap
    best_lap = None
    for t in telemetry:
        if t.sector_1_time and t.sector_2_time and t.sector_3_time:
            lap_time = t.sector_1_time + t.sector_2_time + t.sector_3_time
            if best_lap is None or lap_time < best_lap:
                best_lap = lap_time
    
    last_lap = None
    if latest.sector_1_time and latest.sector_2_time and latest.sector_3_time:
        last_lap = latest.sector_1_time + latest.sector_2_time + latest.sector_3_time
    
    sector_times = [
        latest.sector_1_time,
        latest.sector_2_time,
        latest.sector_3_time
    ]
    
    speed_history = [t.speed_trap_kmh for t in telemetry if t.speed_trap_kmh][:20]
    
    return TelemetryDashboard(
        driver_id=UUID(driver_id),
        driver_name="Driver Name",  # Would join
        current_lap=latest.lap_number,
        best_lap_time=f"{best_lap:.3f}" if best_lap else None,
        last_lap_time=f"{last_lap:.3f}" if last_lap else None,
        sector_times=sector_times,
        speed_history=speed_history,
        drs_activations=sum(1 for t in telemetry if t.drs_active),
        tire_wear=None,  # Would calculate from tire_age_laps
        fuel_remaining=latest.fuel_load_kg
    )


@router.get("/race/{race_id}", response_model=PaginatedResponse[TelemetryResponse])
async def get_race_telemetry(
    race_id: str,
    driver_id: Optional[str] = None,
    lap: Optional[int] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all telemetry data for a race.
    
    Filter by driver and/or lap number.
    """
    from uuid import UUID
    
    query = select(TelemetryData).where(TelemetryData.race_id == UUID(race_id))
    
    if driver_id:
        query = query.where(TelemetryData.driver_id == UUID(driver_id))
    if lap:
        query = query.where(TelemetryData.lap_number == lap)
    
    query = query.order_by(desc(TelemetryData.timestamp))
    
    # Count
    count_result = await db.execute(query)
    total = len(count_result.scalars().all())
    
    # Paginate
    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    telemetry = result.scalars().all()
    
    return PaginatedResponse(
        items=[TelemetryResponse.model_validate(t) for t in telemetry],
        total=total,
        page=page,
        limit=limit,
        pages=max(1, (total + limit - 1) // limit)
    )


@router.post("/", response_model=TelemetryResponse, status_code=status.HTTP_201_CREATED)
async def create_telemetry(
    data: TelemetryCreate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Create telemetry data point (admin/race control only).
    
    Used for ingesting live race data.
    """
    telemetry = TelemetryData(**data.model_dump())
    db.add(telemetry)
    await db.commit()
    await db.refresh(telemetry)
    
    return TelemetryResponse.model_validate(telemetry)

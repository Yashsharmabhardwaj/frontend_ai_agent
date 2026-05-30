from typing import Optional
from fastapi import APIRouter, Depends, Query, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.core.database import get_db
from app.core.exceptions import ResourceNotFoundError
from app.models.driver import Driver
from app.schemas.driver import DriverCreate, DriverUpdate, DriverResponse, DriverStats
from app.schemas.common import PaginatedResponse, APIResponse
from app.services.auth import get_current_active_user, get_current_superuser
from app.services.storage import storage_service

router = APIRouter(prefix="/api/drivers", tags=["Drivers"])


@router.get("/", response_model=PaginatedResponse[DriverResponse])
async def list_drivers(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    team: Optional[str] = None,
    nationality: Optional[str] = None,
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db)
):
    """
    List F1 drivers with filtering.
    
    Returns paginated list of drivers with career stats.
    """
    query = select(Driver)
    
    if active_only:
        query = query.where(Driver.is_active == True)
    if team:
        query = query.where(Driver.team.ilike(f"%{team}%"))
    if nationality:
        query = query.where(Driver.nationality.ilike(f"%{nationality}%"))
    
    query = query.order_by(desc(Driver.championships), desc(Driver.race_wins))
    
    # Count
    count_result = await db.execute(query)
    total = len(count_result.scalars().all())
    
    # Paginate
    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    drivers = result.scalars().all()
    
    return PaginatedResponse(
        items=[DriverResponse.model_validate(d) for d in drivers],
        total=total,
        page=page,
        limit=limit,
        pages=max(1, (total + limit - 1) // limit)
    )


@router.get("/featured", response_model=APIResponse[list[DriverResponse]])
async def get_featured_drivers(
    limit: int = Query(4, ge=1, le=10),
    db: AsyncSession = Depends(get_db)
):
    """
    Get featured drivers for showcase.
    
    Returns top active drivers sorted by championships and wins.
    """
    query = (
        select(Driver)
        .where(Driver.is_active == True)
        .order_by(desc(Driver.championships), desc(Driver.race_wins))
        .limit(limit)
    )
    result = await db.execute(query)
    drivers = result.scalars().all()
    
    return APIResponse(
        data=[DriverResponse.model_validate(d) for d in drivers],
        message="Featured drivers retrieved"
    )


@router.get("/{driver_id}", response_model=DriverResponse)
async def get_driver(
    driver_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get single driver by ID.
    
    Includes full career statistics and bio.
    """
    from uuid import UUID
    result = await db.execute(select(Driver).where(Driver.id == UUID(driver_id)))
    driver = result.scalar_one_or_none()
    
    if not driver:
        raise ResourceNotFoundError("Driver not found")
    
    return DriverResponse.model_validate(driver)


@router.get("/{driver_id}/stats", response_model=DriverStats)
async def get_driver_stats(
    driver_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed career statistics for driver.
    """
    from uuid import UUID
    result = await db.execute(select(Driver).where(Driver.id == UUID(driver_id)))
    driver = result.scalar_one_or_none()
    
    if not driver:
        raise ResourceNotFoundError("Driver not found")
    
    return DriverStats(
        championships=driver.championships,
        race_wins=driver.race_wins,
        podiums=driver.podiums,
        pole_positions=driver.pole_positions,
        fastest_laps=driver.fastest_laps,
        races_entered=driver.stats.get("races_entered") if driver.stats else None,
        points_scored=driver.stats.get("points_scored") if driver.stats else None,
        seasons_active=driver.stats.get("seasons_active") if driver.stats else None
    )


@router.post("/", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
async def create_driver(
    data: DriverCreate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new driver (admin only).
    """
    driver = Driver(**data.model_dump())
    db.add(driver)
    await db.commit()
    await db.refresh(driver)
    
    return DriverResponse.model_validate(driver)


@router.patch("/{driver_id}", response_model=DriverResponse)
async def update_driver(
    driver_id: str,
    data: DriverUpdate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Update driver details (admin only).
    """
    from uuid import UUID
    result = await db.execute(select(Driver).where(Driver.id == UUID(driver_id)))
    driver = result.scalar_one_or_none()
    
    if not driver:
        raise ResourceNotFoundError("Driver not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(driver, field, value)
    
    await db.commit()
    await db.refresh(driver)
    
    return DriverResponse.model_validate(driver)


@router.post("/{driver_id}/upload", response_model=APIResponse[dict])
async def upload_driver_media(
    driver_id: str,
    file: UploadFile = File(...),
    media_type: str = Query("portrait", enum=["portrait", "helmet"]),
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload driver portrait or helmet image (admin only).
    """
    from uuid import UUID
    
    result = await db.execute(select(Driver).where(Driver.id == UUID(driver_id)))
    driver = result.scalar_one_or_none()
    
    if not driver:
        raise ResourceNotFoundError("Driver not found")
    
    folder = f"drivers/{driver_id}"
    url = await storage_service.upload_file(
        file.file,
        file.filename,
        file.content_type or "image/jpeg",
        folder
    )
    
    if media_type == "portrait":
        driver.portrait_url = url
    else:
        driver.helmet_url = url
    
    await db.commit()
    
    return APIResponse(
        data={"url": url, "type": media_type},
        message="Image uploaded successfully"
    )

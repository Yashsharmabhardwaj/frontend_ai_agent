from typing import Optional, Any
from fastapi import APIRouter, Depends, Query, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.core.database import get_db
from app.core.exceptions import ResourceNotFoundError, AuthorizationError
from app.models.car import F1Car
from app.schemas.car import CarCreate, CarUpdate, CarResponse, CarCustomization, CarStats
from app.schemas.common import PaginatedResponse, APIResponse
from app.services.auth import get_current_active_user, get_current_superuser
from app.services.storage import storage_service

router = APIRouter(prefix="/api/cars", tags=["F1 Cars"])


@router.get("/", response_model=PaginatedResponse[CarResponse])
async def list_cars(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    team: Optional[str] = None,
    year: Optional[int] = None,
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db)
):
    """
    List F1 cars with filtering.
    
    Returns paginated list of cars. Filter by team, year, or active status.
    """
    query = select(F1Car)
    
    if active_only:
        query = query.where(F1Car.is_active == True)
    if team:
        query = query.where(F1Car.team.ilike(f"%{team}%"))
    if year:
        query = query.where(F1Car.model_year == year)
    
    # Order by year desc, then name
    query = query.order_by(desc(F1Car.model_year), F1Car.name)
    
    # Count total
    count_query = select(F1Car)
    if active_only:
        count_query = count_query.where(F1Car.is_active == True)
    count_result = await db.execute(count_query)
    total = len(count_result.scalars().all())
    
    # Paginate
    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    cars = result.scalars().all()
    
    return PaginatedResponse(
        items=[CarResponse.model_validate(c) for c in cars],
        total=total,
        page=page,
        limit=limit,
        pages=max(1, (total + limit - 1) // limit)
    )


@router.get("/featured", response_model=APIResponse[list[CarResponse]])
async def get_featured_cars(
    limit: int = Query(3, ge=1, le=10),
    db: AsyncSession = Depends(get_db)
):
    """
    Get featured cars for hero section.
    
    Returns top cars for cinematic showcase.
    """
    query = select(F1Car).where(F1Car.is_active == True).order_by(desc(F1Car.model_year)).limit(limit)
    result = await db.execute(query)
    cars = result.scalars().all()
    
    return APIResponse(
        data=[CarResponse.model_validate(c) for c in cars],
        message="Featured cars retrieved"
    )


@router.get("/{car_id}", response_model=CarResponse)
async def get_car(
    car_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get single car by ID.
    
    Includes full specifications and customization options.
    """
    from uuid import UUID
    result = await db.execute(select(F1Car).where(F1Car.id == UUID(car_id)))
    car = result.scalar_one_or_none()
    
    if not car:
        raise ResourceNotFoundError("Car not found")
    
    return CarResponse.model_validate(car)


@router.get("/{car_id}/stats", response_model=CarStats)
async def get_car_stats(
    car_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get calculated performance stats for car.
    """
    from uuid import UUID
    result = await db.execute(select(F1Car).where(F1Car.id == UUID(car_id)))
    car = result.scalar_one_or_none()
    
    if not car:
        raise ResourceNotFoundError("Car not found")
    
    # Calculate weight-to-power ratio
    weight_power_ratio = car.weight_kg / car.horsepower if car.horsepower > 0 else 0
    
    return CarStats(
        top_speed=car.top_speed_kmh,
        horsepower=car.horsepower,
        acceleration_0_100=car.zero_to_100_ms / 1000,  # Convert ms to seconds
        downforce=car.downforce_kg,
        aerodynamics=car.aerodynamics_score,
        weight_power_ratio=round(weight_power_ratio, 2)
    )


@router.post("/{car_id}/customize", response_model=CarResponse)
async def customize_car(
    car_id: str,
    customization: CarCustomization,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Apply color customization to car (user preference, not persisted to car).
    
    Returns car with customized colors. For garage/configurator feature.
    """
    from uuid import UUID
    result = await db.execute(select(F1Car).where(F1Car.id == UUID(car_id)))
    car = result.scalar_one_or_none()
    
    if not car:
        raise ResourceNotFoundError("Car not found")
    
    # In a real implementation, this would save to user's garage/config
    # For now, return car with customized colors
    car_data = CarResponse.model_validate(car).model_dump()
    car_data["primary_color"] = customization.primary_color
    car_data["secondary_color"] = customization.secondary_color
    
    return CarResponse(**car_data)


@router.post("/", response_model=CarResponse, status_code=status.HTTP_201_CREATED)
async def create_car(
    data: CarCreate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new car (admin only).
    """
    car = F1Car(**data.model_dump())
    db.add(car)
    await db.commit()
    await db.refresh(car)
    
    return CarResponse.model_validate(car)


@router.patch("/{car_id}", response_model=CarResponse)
async def update_car(
    car_id: str,
    data: CarUpdate,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Update car details (admin only).
    """
    from uuid import UUID
    result = await db.execute(select(F1Car).where(F1Car.id == UUID(car_id)))
    car = result.scalar_one_or_none()
    
    if not car:
        raise ResourceNotFoundError("Car not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(car, field, value)
    
    await db.commit()
    await db.refresh(car)
    
    return CarResponse.model_validate(car)


@router.post("/{car_id}/upload", response_model=APIResponse[dict])
async def upload_car_model(
    car_id: str,
    file: UploadFile = File(...),
    file_type: str = Query("model", enum=["model", "thumbnail", "gallery"]),
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload 3D model or image for car (admin only).
    
    Supports GLB/GLTF models and images.
    """
    from uuid import UUID
    
    result = await db.execute(select(F1Car).where(F1Car.id == UUID(car_id)))
    car = result.scalar_one_or_none()
    
    if not car:
        raise ResourceNotFoundError("Car not found")
    
    # Upload to S3
    folder = f"cars/{car_id}/{file_type}s"
    url = await storage_service.upload_file(
        file.file,
        file.filename,
        file.content_type or "application/octet-stream",
        folder
    )
    
    # Update car record
    if file_type == "model":
        car.model_url = url
    elif file_type == "thumbnail":
        car.thumbnail_url = url
    else:
        if car.gallery_urls is None:
            car.gallery_urls = []
        car.gallery_urls.append(url)
    
    await db.commit()
    
    return APIResponse(
        data={"url": url, "type": file_type},
        message="File uploaded successfully"
    )

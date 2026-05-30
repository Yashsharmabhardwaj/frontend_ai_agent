from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.exceptions import ResourceNotFoundError, AuthorizationError
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, UserProfile
from app.schemas.common import PaginatedResponse
from app.services.auth import get_current_active_user, get_current_superuser

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed profile for current user.
    """
    # Could include additional stats from related tables
    return UserProfile(
        **UserResponse.model_validate(current_user).model_dump(),
        favorite_team=current_user.team,
        stats={"races_watched": 0, "predictions_made": 0}  # Placeholder
    )


@router.patch("/me", response_model=UserResponse)
async def update_current_user(
    data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update current user profile.
    """
    update_data = data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    await db.commit()
    await db.refresh(current_user)
    
    return UserResponse.model_validate(current_user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user by ID.
    """
    from uuid import UUID
    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    
    if not user:
        raise ResourceNotFoundError("User not found")
    
    return UserResponse.model_validate(user)


@router.get("/", response_model=PaginatedResponse[UserResponse])
async def list_users(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    team: Optional[str] = None,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_db)
):
    """
    List all users (admin only).
    """
    query = select(User).where(User.is_active == True)
    
    if team:
        query = query.where(User.team == team)
    
    # Get total count
    count_result = await db.execute(select(User).where(User.is_active == True))
    total = len(count_result.scalars().all())
    
    # Get paginated results
    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    users = result.scalars().all()
    
    return PaginatedResponse(
        items=[UserResponse.model_validate(u) for u in users],
        total=total,
        page=page,
        limit=limit,
        pages=(total + limit - 1) // limit
    )

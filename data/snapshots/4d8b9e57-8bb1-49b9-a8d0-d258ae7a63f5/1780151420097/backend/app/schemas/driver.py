from datetime import date, datetime
from typing import Any, Optional
from pydantic import BaseModel, Field, ConfigDict
import uuid


class DriverBase(BaseModel):
    """Base driver schema."""
    name: str = Field(..., min_length=1, max_length=100)
    number: int = Field(..., ge=1, le=99)
    team: str = Field(..., min_length=1, max_length=50)
    nationality: str = Field(..., min_length=1, max_length=50)
    birth_date: Optional[date] = None


class DriverCreate(DriverBase):
    """Create driver schema."""
    bio: Optional[str] = None
    stats: Optional[dict[str, Any]] = None


class DriverUpdate(BaseModel):
    """Update driver schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    team: Optional[str] = Field(None, min_length=1, max_length=50)
    bio: Optional[str] = None
    stats: Optional[dict[str, Any]] = None
    championships: Optional[int] = Field(None, ge=0)
    race_wins: Optional[int] = Field(None, ge=0)


class DriverResponse(DriverBase):
    """Driver response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    portrait_url: Optional[str] = None
    helmet_url: Optional[str] = None
    bio: Optional[str] = None
    stats: Optional[dict[str, Any]] = None
    championships: int
    race_wins: int
    podiums: int
    pole_positions: int
    fastest_laps: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class DriverStats(BaseModel):
    """Driver career statistics."""
    championships: int
    race_wins: int
    podiums: int
    pole_positions: int
    fastest_laps: int
    races_entered: Optional[int] = None
    points_scored: Optional[float] = None
    seasons_active: Optional[int] = None

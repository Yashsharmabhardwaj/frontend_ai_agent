from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field, ConfigDict
import uuid


class CarBase(BaseModel):
    """Base car schema."""
    name: str = Field(..., min_length=1, max_length=100)
    team: str = Field(..., min_length=1, max_length=50)
    model_year: int = Field(..., ge=1950, le=2100)
    engine: str = Field(..., min_length=1, max_length=100)
    horsepower: int = Field(..., ge=1)
    top_speed_kmh: int = Field(..., ge=1)
    weight_kg: int = Field(..., ge=1)
    aerodynamics_score: float = Field(..., ge=0, le=10)
    downforce_kg: int = Field(..., ge=0)
    zero_to_100_ms: float = Field(..., ge=0)
    primary_color: str = Field(default="#000000", pattern=r"^#[0-9A-Fa-f]{6}$")
    secondary_color: str = Field(default="#FF0000", pattern=r"^#[0-9A-Fa-f]{6}$")


class CarCreate(CarBase):
    """Create car schema."""
    specs: Optional[dict[str, Any]] = None


class CarUpdate(BaseModel):
    """Update car schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    team: Optional[str] = Field(None, min_length=1, max_length=50)
    horsepower: Optional[int] = Field(None, ge=1)
    top_speed_kmh: Optional[int] = Field(None, ge=1)
    primary_color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    secondary_color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    specs: Optional[dict[str, Any]] = None


class CarResponse(CarBase):
    """Car response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    model_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    gallery_urls: Optional[list[str]] = None
    specs: Optional[dict[str, Any]] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CarCustomization(BaseModel):
    """Car customization options."""
    primary_color: str = Field(..., pattern=r"^#[0-9A-Fa-f]{6}$")
    secondary_color: str = Field(..., pattern=r"^#[0-9A-Fa-f]{6}$")
    accent_color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")


class CarStats(BaseModel):
    """Car performance stats for display."""
    top_speed: int  # km/h
    horsepower: int
    acceleration_0_100: float  # seconds
    downforce: int  # kg
    aerodynamics: float  # score 0-10
    weight_power_ratio: float  # kg per hp

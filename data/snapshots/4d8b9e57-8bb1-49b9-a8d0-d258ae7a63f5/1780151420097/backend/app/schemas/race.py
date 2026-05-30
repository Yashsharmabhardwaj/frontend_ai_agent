from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field, ConfigDict
import uuid


class RaceBase(BaseModel):
    """Base race schema."""
    name: str = Field(..., min_length=1, max_length=100)
    circuit_name: str = Field(..., min_length=1, max_length=100)
    country: str = Field(..., min_length=1, max_length=50)
    round_number: int = Field(..., ge=1, le=30)
    season_year: int = Field(..., ge=1950, le=2100)
    date: datetime
    track_length_km: float = Field(..., gt=0)
    laps: int = Field(..., ge=1)


class RaceCreate(RaceBase):
    """Create race schema."""
    lap_record_time: Optional[str] = None
    lap_record_holder_id: Optional[uuid.UUID] = None
    weather_conditions: Optional[str] = None
    track_map_url: Optional[str] = None
    broadcast_url: Optional[str] = None


class RaceUpdate(BaseModel):
    """Update race schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[datetime] = None
    status: Optional[str] = Field(None, pattern=r"^(upcoming|live|completed|cancelled)$")
    weather_conditions: Optional[str] = None
    broadcast_url: Optional[str] = None


class RaceResponse(RaceBase):
    """Race response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    lap_record_time: Optional[str] = None
    lap_record_holder_id: Optional[uuid.UUID] = None
    lap_record_holder_name: Optional[str] = None
    weather_conditions: Optional[str] = None
    track_map_url: Optional[str] = None
    status: str
    broadcast_url: Optional[str] = None
    highlights_urls: Optional[list[str]] = None
    created_at: datetime
    updated_at: datetime


class RaceResultBase(BaseModel):
    """Base race result."""
    race_id: uuid.UUID
    driver_id: uuid.UUID
    position: int = Field(..., ge=1)
    grid_position: int = Field(..., ge=1)
    points: float = Field(..., ge=0)
    time: Optional[str] = None
    laps_completed: int = Field(..., ge=0)
    status: str = Field(default="finished")


class RaceResultCreate(RaceResultBase):
    """Create race result."""
    fastest_lap_time: Optional[str] = None
    fastest_lap_number: Optional[int] = None
    pit_stops: int = Field(default=0, ge=0)


class RaceResultResponse(RaceResultBase):
    """Race result response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    driver_name: Optional[str] = None
    driver_number: Optional[int] = None
    team: Optional[str] = None
    fastest_lap_time: Optional[str] = None
    fastest_lap_number: Optional[int] = None
    pit_stops: int
    created_at: datetime


class RaceSchedule(BaseModel):
    """Upcoming race schedule."""
    current_round: int
    total_rounds: int
    next_race: Optional[RaceResponse] = None
    upcoming_races: list[RaceResponse]

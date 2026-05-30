from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
import uuid


class TelemetryBase(BaseModel):
    """Base telemetry schema."""
    race_id: uuid.UUID
    driver_id: uuid.UUID
    lap_number: int = Field(..., ge=1)


class TelemetryCreate(TelemetryBase):
    """Create telemetry data."""
    sector_1_time: Optional[float] = None
    sector_2_time: Optional[float] = None
    sector_3_time: Optional[float] = None
    speed_trap_kmh: Optional[int] = None
    drs_active: bool = False
    tire_compound: Optional[str] = None
    tire_age_laps: Optional[int] = None
    fuel_load_kg: Optional[float] = None
    ers_deployed: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class TelemetryUpdate(BaseModel):
    """Update telemetry (for corrections)."""
    sector_1_time: Optional[float] = None
    sector_2_time: Optional[float] = None
    sector_3_time: Optional[float] = None
    drs_active: Optional[bool] = None


class TelemetryResponse(TelemetryBase):
    """Telemetry response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    sector_1_time: Optional[float] = None
    sector_2_time: Optional[float] = None
    sector_3_time: Optional[float] = None
    speed_trap_kmh: Optional[int] = None
    drs_active: bool
    tire_compound: Optional[str] = None
    tire_age_laps: Optional[int] = None
    fuel_load_kg: Optional[float] = None
    ers_deployed: Optional[float] = None
    timestamp: datetime
    created_at: datetime


class LiveTiming(BaseModel):
    """Live timing data for WebSocket."""
    race_id: uuid.UUID
    driver_id: uuid.UUID
    driver_name: str
    position: int
    lap_time: Optional[str] = None
    gap_to_leader: Optional[str] = None
    interval: Optional[str] = None
    tire: Optional[str] = None
    drs: bool = False
    pit_status: str = "track"  # track, pit, out


class TelemetryDashboard(BaseModel):
    """Dashboard telemetry for a driver."""
    driver_id: uuid.UUID
    driver_name: str
    current_lap: int
    best_lap_time: Optional[str] = None
    last_lap_time: Optional[str] = None
    sector_times: list[Optional[float]]
    speed_history: list[int]
    drs_activations: int
    tire_wear: Optional[float] = None  # percentage
    fuel_remaining: Optional[float] = None  # kg

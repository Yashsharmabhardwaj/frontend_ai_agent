from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field
import uuid


class WebSocketMessage(BaseModel):
    """Standard WebSocket message format."""
    type: str  # event type: race_update, telemetry, position_change, etc.
    channel: str  # race:uuid, global, user:uuid
    payload: dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    sender_id: Optional[uuid.UUID] = None


class WebSocketAuth(BaseModel):
    """WebSocket authentication message."""
    token: str


class WebSocketSubscribe(BaseModel):
    """Subscribe to channel."""
    action: str = "subscribe"
    channel: str


class WebSocketUnsubscribe(BaseModel):
    """Unsubscribe from channel."""
    action: str = "unsubscribe"
    channel: str


class RaceUpdatePayload(BaseModel):
    """Race status update."""
    race_id: uuid.UUID
    status: str  # upcoming, live, completed
    current_lap: Optional[int] = None
    leader: Optional[str] = None
    safety_car: bool = False
    red_flag: bool = False


class PositionChangePayload(BaseModel):
    """Position change event."""
    race_id: uuid.UUID
    driver_id: uuid.UUID
    driver_name: str
    old_position: int
    new_position: int
    lap: int


class TelemetryStreamPayload(BaseModel):
    """Real-time telemetry stream."""
    race_id: uuid.UUID
    driver_id: uuid.UUID
    lap_number: int
    sector: int
    speed: int
    drs: bool
    timestamp: datetime

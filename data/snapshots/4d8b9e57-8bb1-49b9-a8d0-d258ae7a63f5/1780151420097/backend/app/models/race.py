import uuid
from datetime import datetime
from typing import Any, Optional, TYPE_CHECKING

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.driver import Driver


class Race(Base):
    """F1 Race/Grand Prix model."""
    
    __tablename__ = "races"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    circuit_name: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str] = mapped_column(String(50), nullable=False)
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    season_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    
    # Track info
    track_length_km: Mapped[float] = mapped_column(Float, nullable=False)
    laps: Mapped[int] = mapped_column(Integer, nullable=False)
    lap_record_time: Mapped[str] = mapped_column(String(20), nullable=True)
    lap_record_holder_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("drivers.id", ondelete="SET NULL"),
        nullable=True
    )
    weather_conditions: Mapped[str] = mapped_column(String(50), nullable=True)
    track_map_url: Mapped[str] = mapped_column(String(500), nullable=True)
    
    # Status: upcoming, live, completed, cancelled
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="upcoming", index=True)
    
    # Media
    broadcast_url: Mapped[str] = mapped_column(String(500), nullable=True)
    highlights_urls: Mapped[list[str]] = mapped_column(ARRAY(String(500)), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    # Relationships
    lap_record_holder: Mapped[Optional["Driver"]] = relationship("Driver", lazy="selectin")


class RaceResult(Base):
    """Race result for each driver."""
    
    __tablename__ = "race_results"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    race_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("races.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    driver_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("drivers.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    grid_position: Mapped[int] = mapped_column(Integer, nullable=False)
    points: Mapped[float] = mapped_column(Float, nullable=False)
    time: Mapped[str] = mapped_column(String(20), nullable=True)
    laps_completed: Mapped[int] = mapped_column(Integer, nullable=False)
    fastest_lap_time: Mapped[str] = mapped_column(String(20), nullable=True)
    fastest_lap_number: Mapped[int] = mapped_column(Integer, nullable=True)
    pit_stops: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="finished")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow
    )

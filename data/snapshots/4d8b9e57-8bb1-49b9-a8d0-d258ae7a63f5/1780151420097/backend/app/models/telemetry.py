import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TelemetryData(Base):
    """Real-time telemetry data from cars."""
    
    __tablename__ = "telemetry_data"
    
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
    lap_number: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Sector times (seconds)
    sector_1_time: Mapped[float] = mapped_column(Float, nullable=True)
    sector_2_time: Mapped[float] = mapped_column(Float, nullable=True)
    sector_3_time: Mapped[float] = mapped_column(Float, nullable=True)
    
    # Car data
    speed_trap_kmh: Mapped[int] = mapped_column(Integer, nullable=True)
    drs_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    tire_compound: Mapped[str] = mapped_column(String(20), nullable=True)
    tire_age_laps: Mapped[int] = mapped_column(Integer, nullable=True)
    fuel_load_kg: Mapped[float] = mapped_column(Float, nullable=True)
    ers_deployed: Mapped[float] = mapped_column(Float, nullable=True)
    
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
        default=datetime.utcnow
    )
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow
    )

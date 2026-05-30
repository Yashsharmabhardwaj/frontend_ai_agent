import uuid
from datetime import datetime, date
from typing import Any, Optional

from sqlalchemy import String, Integer, Date, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Driver(Base):
    """F1 Driver model with statistics."""
    
    __tablename__ = "drivers"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    number: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    team: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    nationality: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    birth_date: Mapped[date] = mapped_column(Date, nullable=True)
    
    # Media
    portrait_url: Mapped[str] = mapped_column(String(500), nullable=True)
    helmet_url: Mapped[str] = mapped_column(String(500), nullable=True)
    
    # Bio
    bio: Mapped[str] = mapped_column(Text, nullable=True)
    
    # Stats as JSON for flexibility
    stats: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=True)
    
    # Career stats
    championships: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    race_wins: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    podiums: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    pole_positions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    fastest_laps: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    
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

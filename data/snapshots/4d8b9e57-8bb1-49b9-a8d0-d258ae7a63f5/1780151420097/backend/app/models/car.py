import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class F1Car(Base):
    """Formula 1 car model with specifications."""
    
    __tablename__ = "f1_cars"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    team: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    model_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    engine: Mapped[str] = mapped_column(String(100), nullable=False)
    horsepower: Mapped[int] = mapped_column(Integer, nullable=False)
    top_speed_kmh: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_kg: Mapped[int] = mapped_column(Integer, nullable=False)
    aerodynamics_score: Mapped[float] = mapped_column(Float, nullable=False)
    downforce_kg: Mapped[int] = mapped_column(Integer, nullable=False)
    zero_to_100_ms: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Customization
    primary_color: Mapped[str] = mapped_column(String(7), nullable=False, default="#000000")
    secondary_color: Mapped[str] = mapped_column(String(7), nullable=False, default="#FF0000")
    
    # Media
    model_url: Mapped[str] = mapped_column(String(500), nullable=True)
    thumbnail_url: Mapped[str] = mapped_column(String(500), nullable=True)
    gallery_urls: Mapped[list[str]] = mapped_column(ARRAY(String(500)), nullable=True)
    
    # Additional specs as JSON
    specs: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=True)
    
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

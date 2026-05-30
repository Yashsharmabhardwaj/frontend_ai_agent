from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict
import uuid


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    name: str = Field(..., min_length=2, max_length=100)
    team: Optional[str] = Field(None, max_length=50)
    role: str = "fan"


class UserCreate(UserBase):
    """Create user schema."""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """Update user schema."""
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    team: Optional[str] = Field(None, max_length=50)
    avatar_url: Optional[str] = Field(None, max_length=500)


class UserResponse(UserBase):
    """User response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    avatar_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class UserProfile(UserResponse):
    """Extended user profile with stats."""
    favorite_team: Optional[str] = None
    stats: Optional[dict] = None

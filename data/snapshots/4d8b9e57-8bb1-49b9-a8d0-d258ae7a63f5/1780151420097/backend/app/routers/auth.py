from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.exceptions import AuthenticationError, ConflictError
from app.models.user import User
from app.schemas.auth import (
    LoginRequest, RegisterRequest, AuthResponse,
    RefreshTokenRequest, TokenResponse, PasswordChangeRequest
)
from app.schemas.user import UserResponse
from app.services.auth import (
    verify_password, get_password_hash, create_token_response,
    decode_token, get_current_user, get_current_active_user
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user account.
    
    Creates a new fan account with the provided email, password, and name.
    Returns the user profile and authentication tokens.
    """
    # Check if email exists
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise ConflictError("Email already registered")
    
    # Create user
    user = User(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        name=data.name,
        team=data.team,
        role="fan"
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    # Generate tokens
    tokens = create_token_response(user.id)
    
    return AuthResponse(
        user=UserResponse.model_validate(user),
        tokens=tokens
    )


@router.post("/login", response_model=AuthResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and return tokens.
    
    Validates credentials and returns access/refresh token pair.
    """
    # Find user
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(data.password, user.hashed_password):
        raise AuthenticationError("Invalid email or password")
    
    if not user.is_active:
        raise AuthenticationError("Account is disabled")
    
    # Generate tokens
    tokens = create_token_response(user.id)
    
    return AuthResponse(
        user=UserResponse.model_validate(user),
        tokens=tokens
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(data: RefreshTokenRequest):
    """
    Refresh access token using refresh token.
    
    Returns new access/refresh token pair.
    """
    payload = decode_token(data.refresh_token)
    
    if payload.type != "refresh":
        raise AuthenticationError("Invalid token type")
    
    import uuid
    tokens = create_token_response(uuid.UUID(payload.sub))
    return tokens


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    current_user: User = Depends(get_current_user)
):
    """
    Log out current user.
    
    Client should discard tokens. Server-side token blacklist could be implemented.
    """
    # In a full implementation, add token to blacklist in Redis
    return None


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current authenticated user profile.
    """
    return UserResponse.model_validate(current_user)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    data: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change current user's password.
    
    Requires current password for verification.
    """
    if not verify_password(data.current_password, current_user.hashed_password):
        raise AuthenticationError("Current password is incorrect")
    
    current_user.hashed_password = get_password_hash(data.new_password)
    await db.commit()
    
    return None

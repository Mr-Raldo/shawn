"""
Authentication endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime
from app.schemas.auth_schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    RefreshTokenRequest,
    PasswordChangeRequest
)
from app.models.user import UserCreate, UserResponse
from app.auth.jwt_handler import (
    verify_password,
    hash_password,
    create_access_token,
    create_refresh_token,
    decode_access_token
)
from app.auth.dependencies import get_current_active_user, require_admin
from app.database import get_db, get_service_db
from app.config import settings
from app.utils.exceptions import AuthenticationException

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user_public(
    user_data: RegisterRequest,
    db = Depends(get_service_db)
):
    """
    Public user registration

    Creates a new user account with the default 'operator' role.
    """
    # Check if username already exists
    existing_user = db.table("users").select("id").eq("username", user_data.username).execute()
    if existing_user.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    # Check if email already exists
    existing_email = db.table("users").select("id").eq("email", user_data.email).execute()
    if existing_email.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = hash_password(user_data.password)

    # Insert user with default operator role
    new_user = {
        "username": user_data.username,
        "email": user_data.email,
        "hashed_password": hashed_password,
        "full_name": user_data.full_name,
        "role": "operator",
        "is_active": True
    }

    response = db.table("users").insert(new_user).execute()

    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )

    return response.data[0]


@router.post("/register/admin", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user_admin(
    user_data: UserCreate,
    db = Depends(get_service_db),
    current_user: dict = Depends(require_admin)
):
    """
    Register a new user with a specific role (Admin only)

    Only administrators can create new user accounts with custom roles.
    """
    # Check if username already exists
    existing_user = db.table("users").select("id").eq("username", user_data.username).execute()
    if existing_user.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    # Check if email already exists
    existing_email = db.table("users").select("id").eq("email", user_data.email).execute()
    if existing_email.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = hash_password(user_data.password)

    # Insert user
    new_user = {
        "username": user_data.username,
        "email": user_data.email,
        "hashed_password": hashed_password,
        "full_name": user_data.full_name,
        "role": user_data.role.value,
        "is_active": True
    }

    response = db.table("users").insert(new_user).execute()

    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )

    return response.data[0]


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    db = Depends(get_db)
):
    """
    User login endpoint

    Returns JWT access token and refresh token on successful authentication.
    """
    # Fetch user by username or email
    response = db.table("users").select("*").eq("username", login_data.username).execute()

    if not response.data:
        # Try login by email if username lookup failed
        response = db.table("users").select("*").eq("email", login_data.username).execute()

    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = response.data[0]

    # Verify password
    if not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if user is active
    if not user.get("is_active"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Update last login
    db.table("users").update({"last_login": datetime.utcnow().isoformat()}).eq("id", user["id"]).execute()

    # Create tokens
    token_data = {
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"]
    }

    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.JWT_EXPIRATION_MINUTES * 60
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db = Depends(get_db)
):
    """
    Refresh access token using refresh token
    """
    try:
        # Decode refresh token
        payload = decode_access_token(refresh_data.refresh_token)

        user_id = payload.get("user_id")
        username = payload.get("username")
        role = payload.get("role")

        if not all([user_id, username, role]):
            raise AuthenticationException("Invalid refresh token")

        # Verify user still exists and is active
        response = db.table("users").select("is_active").eq("id", user_id).execute()

        if not response.data or not response.data[0].get("is_active"):
            raise AuthenticationException("User not found or inactive")

        # Create new tokens
        token_data = {
            "user_id": user_id,
            "username": username,
            "role": role
        }

        new_access_token = create_access_token(token_data)
        new_refresh_token = create_refresh_token(token_data)

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=settings.JWT_EXPIRATION_MINUTES * 60
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Get current authenticated user information
    """
    return current_user


@router.post("/change-password")
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: dict = Depends(get_current_active_user),
    db = Depends(get_db)
):
    """
    Change current user's password
    """
    # Verify old password
    if not verify_password(password_data.old_password, current_user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect old password"
        )

    # Hash new password
    new_hashed_password = hash_password(password_data.new_password)

    # Update password
    response = db.table("users").update({
        "hashed_password": new_hashed_password
    }).eq("id", current_user["id"]).execute()

    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update password"
        )

    return {"message": "Password changed successfully"}

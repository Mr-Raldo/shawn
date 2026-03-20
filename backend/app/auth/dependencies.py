"""
FastAPI dependencies for authentication and authorization
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from app.auth.jwt_handler import decode_access_token
from app.database import get_db
from app.utils.exceptions import AuthenticationException, AuthorizationException
from app.utils.constants import UserRole

# HTTP Bearer token scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_db)
) -> dict:
    """
    Dependency to get the current authenticated user from JWT token

    Args:
        credentials: HTTP Bearer credentials containing JWT token
        db: Database client

    Returns:
        Dictionary containing user information

    Raises:
        HTTPException: If authentication fails
    """
    try:
        token = credentials.credentials
        payload = decode_access_token(token)

        user_id: str = payload.get("user_id")
        username: str = payload.get("username")

        if user_id is None or username is None:
            raise AuthenticationException(
                message="Invalid token payload",
                details={"reason": "Missing user_id or username"}
            )

        # Verify user still exists and is active
        response = db.table("users").select("*").eq("id", user_id).execute()

        if not response.data:
            raise AuthenticationException(
                message="User not found",
                details={"user_id": user_id}
            )

        user = response.data[0]

        if not user.get("is_active"):
            raise AuthenticationException(
                message="User account is inactive",
                details={"user_id": user_id}
            )

        return user

    except AuthenticationException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Dependency to ensure user is active

    Args:
        current_user: Current user from get_current_user dependency

    Returns:
        Active user dictionary
    """
    return current_user


def require_role(*allowed_roles: UserRole):
    """
    Dependency factory to require specific roles

    Usage:
        @app.get("/admin")
        async def admin_route(user = Depends(require_role(UserRole.ADMIN))):
            ...

    Args:
        allowed_roles: Roles that are allowed to access the endpoint

    Returns:
        Dependency function that validates user role
    """
    async def role_checker(current_user: dict = Depends(get_current_active_user)) -> dict:
        user_role = current_user.get("role")

        try:
            if UserRole(user_role) not in allowed_roles:
                raise AuthorizationException(
                    message="Insufficient permissions",
                    details={
                        "user_role": user_role,
                        "required_roles": [r.value for r in allowed_roles]
                    }
                )
        except (ValueError, AuthorizationException) as e:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to access this resource"
            )

        return current_user

    return role_checker


# Common role dependencies
require_admin = require_role(UserRole.ADMIN)
require_investigator = require_role(UserRole.ADMIN, UserRole.INVESTIGATOR)
require_operator = require_role(UserRole.ADMIN, UserRole.INVESTIGATOR, UserRole.OPERATOR)

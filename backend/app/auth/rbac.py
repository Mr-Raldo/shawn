"""
Role-Based Access Control (RBAC) implementation
"""
from typing import List
from app.utils.constants import UserRole
from app.utils.exceptions import AuthorizationException


# Define role permissions hierarchy
ROLE_PERMISSIONS = {
    UserRole.ADMIN: {
        "claims": ["create", "read", "update", "delete", "investigate"],
        "users": ["create", "read", "update", "delete"],
        "reports": ["read", "export"],
        "audit_logs": ["read"],
        "settings": ["read", "update"]
    },
    UserRole.INVESTIGATOR: {
        "claims": ["read", "update", "investigate"],
        "reports": ["read"],
        "audit_logs": ["read"],
    },
    UserRole.OPERATOR: {
        "claims": ["create", "read"],
        "reports": ["read"],
    }
}


def check_permission(user_role: str, resource: str, action: str) -> bool:
    """
    Check if a user role has permission for a specific action on a resource

    Args:
        user_role: User's role (admin, investigator, operator)
        resource: Resource being accessed (claims, users, reports, etc.)
        action: Action being performed (create, read, update, delete, etc.)

    Returns:
        True if permission granted, False otherwise
    """
    try:
        role = UserRole(user_role)
    except ValueError:
        return False

    permissions = ROLE_PERMISSIONS.get(role, {})
    allowed_actions = permissions.get(resource, [])

    return action in allowed_actions


def require_permission(user_role: str, resource: str, action: str) -> None:
    """
    Require a specific permission, raise exception if not granted

    Args:
        user_role: User's role
        resource: Resource being accessed
        action: Action being performed

    Raises:
        AuthorizationException: If permission is not granted
    """
    if not check_permission(user_role, resource, action):
        raise AuthorizationException(
            message=f"Insufficient permissions for {action} on {resource}",
            details={
                "role": user_role,
                "resource": resource,
                "action": action,
                "required": f"{resource}:{action}"
            }
        )


def require_roles(user_role: str, allowed_roles: List[UserRole]) -> None:
    """
    Require user to have one of the allowed roles

    Args:
        user_role: User's current role
        allowed_roles: List of roles that are allowed

    Raises:
        AuthorizationException: If user doesn't have required role
    """
    try:
        role = UserRole(user_role)
    except ValueError:
        raise AuthorizationException(
            message="Invalid user role",
            details={"role": user_role}
        )

    if role not in allowed_roles:
        raise AuthorizationException(
            message="Access denied - insufficient role",
            details={
                "user_role": user_role,
                "required_roles": [r.value for r in allowed_roles]
            }
        )

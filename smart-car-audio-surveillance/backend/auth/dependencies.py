"""
Authentication dependencies and role-based access control
"""
from fastapi import Depends, HTTPException, status
from models.user import User, UserRole
from auth.utils import get_current_active_user


class RoleChecker:
    """Role-based access control checker"""
    
    def __init__(self, allowed_roles: list[UserRole]):
        self.allowed_roles = allowed_roles
    
    def __call__(self, user: User = Depends(get_current_active_user)):
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return user


# Role-based dependencies
allow_car_owner = RoleChecker([UserRole.CAR_OWNER, UserRole.ADMIN])
allow_iot_team = RoleChecker([UserRole.IOT_TEAM, UserRole.ADMIN])
allow_service_staff = RoleChecker([UserRole.SERVICE_STAFF, UserRole.ADMIN])
allow_admin = RoleChecker([UserRole.ADMIN])
allow_all = RoleChecker([UserRole.CAR_OWNER, UserRole.IOT_TEAM, UserRole.SERVICE_STAFF, UserRole.ADMIN])

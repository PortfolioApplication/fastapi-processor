from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from portfolio_backend.core.config import settings
from portfolio_backend.dependencies.auth_depends import (
    CurrentUserDependency,
    SuperAdminDependency,
    get_super_admin,
)
from portfolio_backend.dependencies.service_dependencies import get_user_service
from portfolio_backend.persistence.schemas.users_schema import (
    tokenResponseSchema,
    userCreateSchema,
    userListResponseSchema,
    userLoginSchema,
    userResponseSchema,
    userUpdateSchema,
)
from portfolio_backend.service.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


UserServiceDependency = Annotated[UserService, Depends(get_user_service)]


# 1. Signup - Public
@router.post(
    "/signup",
    response_model=userResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def signup_route(
    createUser: userCreateSchema,
    service: UserServiceDependency,
):
    return service.create_user(createUser)


# 2. Login - Public
@router.post(
    "/login",
    response_model=tokenResponseSchema,
)
def login_route(
    loginData: userLoginSchema,
    service: UserServiceDependency,
):
    return service.login_user(loginData)


# 3. Get own profile - Authenticated user
@router.get(
    "/profile",
    response_model=userResponseSchema,
)
def get_user(
    current_user: CurrentUserDependency,
):
    return current_user


# 4. Get all users - Super admin only
@router.get(
    "/",
    response_model=userListResponseSchema,
    dependencies=[Depends(get_super_admin)],
)
def get_all_users(
    service: UserServiceDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
):
    return service.list_users(page, limit)


# 5. Get user by email - Super admin only
@router.get(
    "/email/{email}",
    response_model=userResponseSchema,
    dependencies=[Depends(get_super_admin)],
)
def get_user_by_email(
    email: str,
    service: UserServiceDependency,
):
    return service.get_user_by_email(email)


# 6. Get user by ID - Super admin only
@router.get(
    "/{user_id}",
    response_model=userResponseSchema,
    dependencies=[Depends(get_super_admin)],
)
def get_user_by_id(
    user_id: int,
    service: UserServiceDependency,
):
    return service.get_user_by_id(user_id)


# 7. Update user - Account owner or super admin
@router.put(
    "/{user_id}",
    response_model=userResponseSchema,
)
def update_user(
    user_id: int,
    updateData: userUpdateSchema,
    service: UserServiceDependency,
    current_user: CurrentUserDependency,
):
    is_super_admin = current_user.email == settings.SUPER_ADMIN_EMAIL

    if current_user.id != user_id and not is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile",
        )

    return service.update_user(user_id, updateData)


# 8. Delete user - Super admin only
@router.delete(
    "/{user_id}",
    response_model=userResponseSchema,
)
def delete_user(
    user_id: int,
    service: UserServiceDependency,
    admin: SuperAdminDependency,
):
    # Prevent deletion of the super admin account
    if admin.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super admin account cannot be deleted",
        )

    return service.delete_user(user_id)

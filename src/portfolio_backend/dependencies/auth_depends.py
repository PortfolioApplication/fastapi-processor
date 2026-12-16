from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from portfolio_backend.core.config import settings
from portfolio_backend.core.jwt import verify_access_token
from portfolio_backend.db.db import getDb
from portfolio_backend.persistence.models.user_models import UserModel

bearer_scheme = HTTPBearer()

TokenDependency = Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]
DatabaseDependency = Annotated[Session, Depends(getDb)]


# Authentication
def get_currentUser(
    token: TokenDependency,
    db: DatabaseDependency,
) -> UserModel:

    # Step 1: Verify JWT token
    payload = verify_access_token(token.credentials)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Step 2: Get user ID from token payload
    user_id_claim = payload.get("sub")

    if user_id_claim is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = int(user_id_claim)
    except TypeError, ValueError, OverflowError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    # Step 3: Find user in database
    current_user = db.query(UserModel).filter(UserModel.id == user_id).first()

    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Step 4: Check whether user is active
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    return current_user


# Reusable current user dependency
CurrentUserDependency = Annotated[
    UserModel,
    Depends(get_currentUser),
]


# Super admin authorization
def get_super_admin(
    current_user: CurrentUserDependency,
) -> UserModel:

    if current_user.email != settings.SUPER_ADMIN_EMAIL:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super admin access required",
        )

    return current_user


# Reusable super admin dependency
SuperAdminDependency = Annotated[
    UserModel,
    Depends(get_super_admin),
]

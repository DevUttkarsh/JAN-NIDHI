from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.permissions import RoleCode
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.database.connection import get_db
from app.models import Role, User
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserSummarySchema,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled")

    role_code = user.role.code if user.role else RoleCode.PUBLIC_CITIZEN.value
    return TokenResponse(
        access_token=create_access_token(str(user.id), role_code),
        refresh_token=create_refresh_token(str(user.id), role_code),
        role=role_code,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
    )


@router.post("/register", response_model=UserSummarySchema, status_code=status.HTTP_201_CREATED)
def register_citizen(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
    citizen_role = db.scalar(select(Role).where(Role.code == RoleCode.PUBLIC_CITIZEN.value))
    if not citizen_role:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Default citizen role missing")

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
        role_id=citizen_role.id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserSummarySchema(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=citizen_role.code,
        is_active=user.is_active,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    decoded = decode_token(payload.refresh_token)
    if not decoded or decoded.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    user = db.get(User, UUID(str(decoded.get("sub"))))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account unavailable")
    role_code = user.role.code if user.role else RoleCode.PUBLIC_CITIZEN.value
    return TokenResponse(
        access_token=create_access_token(str(user.id), role_code),
        refresh_token=create_refresh_token(str(user.id), role_code),
        role=role_code,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
    )


@router.get("/me", response_model=UserSummarySchema)
def get_me(current_user: User = Depends(get_current_user)):
    return UserSummarySchema(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role.code,
        is_active=current_user.is_active,
    )

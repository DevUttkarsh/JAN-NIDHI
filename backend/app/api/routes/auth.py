import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.config import get_settings
from app.core.permissions import PermissionCode, RoleCode
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.database.connection import get_db
from app.models import OtpCode, Role, User
from app.schemas.auth import (
    LoginRequest,
    OtpRequestPayload,
    OtpRequestResponse,
    OtpVerifyPayload,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserSummarySchema,
)
from app.services.email_service import send_email

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _hash_otp(email: str, code: str) -> str:
    return hashlib.sha256(f"{email.lower()}:{code}".encode()).hexdigest()


def _as_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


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


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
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
    return TokenResponse(
        access_token=create_access_token(str(user.id), citizen_role.code),
        refresh_token=create_refresh_token(str(user.id), citizen_role.code),
        role=citizen_role.code,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
    )


@router.post("/otp/request", response_model=OtpRequestResponse)
async def request_otp(payload: OtpRequestPayload, db: Session = Depends(get_db)):
    settings = get_settings()
    now = datetime.now(UTC)
    email_norm = payload.email.lower()

    latest = db.scalar(
        select(OtpCode)
        .where(OtpCode.email == email_norm, OtpCode.is_used.is_(False))
        .order_by(OtpCode.created_at.desc())
        .limit(1)
    )
    if latest and _as_utc(latest.resend_available_at) > now:
        remaining = int((_as_utc(latest.resend_available_at) - now).total_seconds()) + 1
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Please wait {remaining}s before requesting a new OTP.",
            headers={"Retry-After": str(remaining)},
        )

    code = f"{secrets.randbelow(900000) + 100000}"
    otp_row = OtpCode(
        email=email_norm,
        purpose=payload.purpose,
        code_hash=_hash_otp(email_norm, code),
        expires_at=now + timedelta(seconds=settings.OTP_EXPIRY_SECONDS),
        resend_available_at=now + timedelta(seconds=settings.OTP_RESEND_COOLDOWN_SECONDS),
        last_sent_at=now,
    )
    db.add(otp_row)
    db.commit()

    delivery = await send_email(
        to_email=payload.email,
        subject="JAN NIDHI — Your One-Time Login Passcode (OTP)",
        body_text=(
            f"Your JAN NIDHI verification code is: {code}\n\n"
            f"This code expires in {settings.OTP_EXPIRY_SECONDS // 60} minutes. "
            f"You may request another code after {settings.OTP_RESEND_COOLDOWN_SECONDS} seconds."
        ),
    )
    email_sent = bool(delivery.get("sent"))
    dev_preview = code if (not email_sent and settings.ENVIRONMENT in {"development", "test"}) else None

    return OtpRequestResponse(
        message=(
            "OTP dispatched to your email."
            if email_sent
            else "OTP generated (SMTP not configured locally; using development preview code)."
        ),
        email=payload.email,
        expires_in_seconds=settings.OTP_EXPIRY_SECONDS,
        resend_cooldown_seconds=settings.OTP_RESEND_COOLDOWN_SECONDS,
        email_sent=email_sent,
        dev_otp_preview=dev_preview,
    )


@router.post("/otp/verify", response_model=TokenResponse)
def verify_otp(payload: OtpVerifyPayload, db: Session = Depends(get_db)):
    now = datetime.now(UTC)
    email_norm = payload.email.lower()
    otp_row = db.scalar(
        select(OtpCode)
        .where(OtpCode.email == email_norm, OtpCode.is_used.is_(False))
        .order_by(OtpCode.created_at.desc())
        .limit(1)
    )
    if not otp_row:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No active OTP found; request a new code.")
    if _as_utc(otp_row.expires_at) < now:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP has expired; please resend.")
    if otp_row.attempts >= 5:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many invalid attempts; request a new OTP.")

    if otp_row.code_hash != _hash_otp(email_norm, payload.otp_code):
        otp_row.attempts += 1
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid OTP code.")

    otp_row.is_used = True
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user:
        citizen_role = db.scalar(select(Role).where(Role.code == RoleCode.PUBLIC_CITIZEN.value))
        if not citizen_role:
            raise HTTPException(status_code=500, detail="Default citizen role missing")
        user = User(
            email=payload.email,
            full_name=payload.full_name or payload.email.split("@")[0],
            password_hash=hash_password(secrets.token_urlsafe(24)),
            role_id=citizen_role.id,
            is_active=True,
        )
        db.add(user)
        db.flush()

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled")

    db.commit()
    db.refresh(user)
    role_code = user.role.code if user.role else RoleCode.PUBLIC_CITIZEN.value
    return TokenResponse(
        access_token=create_access_token(str(user.id), role_code),
        refresh_token=create_refresh_token(str(user.id), role_code),
        role=role_code,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
    )


@router.post("/send-credentials")
async def send_login_credentials_email(
    recipient_email: str,
    _: User = Depends(require_permission(PermissionCode.MANAGE_SYSTEM_CONFIG)),
):
    """Send platform access instructions to a configured recipient when email provider is active."""
    settings = get_settings()
    body = (
        "JAN NIDHI Platform Login Credentials\n\n"
        f"Admin Portal URL: /admin/login\n"
        f"Super Admin Email: {settings.ADMIN_BOOTSTRAP_EMAIL}\n"
        f"Bootstrap Password: {settings.ADMIN_BOOTSTRAP_PASSWORD}\n\n"
        "Please change the bootstrap password after first login in production."
    )
    res = await send_email(
        to_email=recipient_email,
        subject="JAN NIDHI — Platform Login Credentials",
        body_text=body,
    )
    return {"recipient": recipient_email, **res}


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

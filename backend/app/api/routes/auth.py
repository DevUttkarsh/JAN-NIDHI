import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import func, select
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
from app.services.sms_service import normalize_phone_number, send_sms_otp

router = APIRouter(prefix="/auth", tags=["Authentication"])
_EMAIL_ADAPTER = TypeAdapter(EmailStr)


def _hash_otp(target: str, code: str) -> str:
    return hashlib.sha256(f"{target.lower()}:{code}".encode()).hexdigest()


def _as_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _normalize_email(raw: str) -> str:
    cleaned = raw.strip().lower()
    try:
        return str(_EMAIL_ADAPTER.validate_python(cleaned)).lower()
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Enter a valid email address.",
        ) from exc


def _normalize_phone(raw: str) -> str:
    try:
        return normalize_phone_number(raw)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc


def _resolve_target(
    *,
    channel: Literal["email", "phone"] | None = None,
    email: str | None = None,
    phone_number: str | None = None,
    identifier: str | None = None,
) -> tuple[Literal["email", "phone"], str]:
    if channel == "email":
        raw = email or identifier
        if not raw:
            raise HTTPException(status_code=422, detail="Email address is required.")
        return "email", _normalize_email(raw)

    if channel == "phone":
        raw = phone_number or identifier
        if not raw:
            raise HTTPException(status_code=422, detail="Phone number is required.")
        return "phone", _normalize_phone(raw)

    if email:
        return "email", _normalize_email(email)
    if phone_number:
        return "phone", _normalize_phone(phone_number)
    if identifier:
        candidate = identifier.strip()
        if "@" in candidate:
            return "email", _normalize_email(candidate)
        return "phone", _normalize_phone(candidate)

    raise HTTPException(status_code=422, detail="Provide an email address or phone number.")


def _find_user_by_target(db: Session, channel: Literal["email", "phone"], target: str) -> User | None:
    if channel == "email":
        return db.scalar(select(User).where(func.lower(User.email) == target.lower()))
    return db.scalar(select(User).where(User.phone_number == target))


def _token_response(user: User, role_code: str | None = None) -> TokenResponse:
    resolved_role = role_code or (user.role.code if user.role else RoleCode.PUBLIC_CITIZEN.value)
    return TokenResponse(
        access_token=create_access_token(str(user.id), resolved_role),
        refresh_token=create_refresh_token(str(user.id), resolved_role),
        role=resolved_role,
        user_id=user.id,
        email=user.email,
        phone_number=user.phone_number,
        full_name=user.full_name,
    )


def _consume_valid_otp(db: Session, *, targets: list[str], otp_code: str) -> OtpCode:
    now = datetime.now(UTC)
    otp_row = db.scalar(
        select(OtpCode)
        .where(
            (OtpCode.target.in_(targets)) | (OtpCode.email.in_(targets)),
            OtpCode.is_used.is_(False),
        )
        .order_by(OtpCode.created_at.desc())
        .limit(1)
    )
    if not otp_row:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active OTP found; request a new code.",
        )
    if _as_utc(otp_row.expires_at) < now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP has expired; please resend.",
        )
    if otp_row.attempts >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many invalid attempts; request a new OTP.",
        )

    expected_target = otp_row.target or (otp_row.email or "")
    if otp_row.code_hash != _hash_otp(expected_target, otp_code):
        otp_row.attempts += 1
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid OTP code.")

    otp_row.is_used = True
    return otp_row


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    channel, target = _resolve_target(
        email=payload.email,
        phone_number=payload.phone_number,
        identifier=payload.identifier,
    )
    user = _find_user_by_target(db, channel, target)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/phone number or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled")

    return _token_response(user)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_citizen(payload: RegisterRequest, db: Session = Depends(get_db)):
    email_norm = _normalize_email(payload.email) if payload.email else None
    phone_norm = _normalize_phone(payload.phone_number) if payload.phone_number else None

    if email_norm and db.scalar(select(User).where(func.lower(User.email) == email_norm)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
    if phone_norm and db.scalar(select(User).where(User.phone_number == phone_norm)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone number is already registered")

    if payload.otp_code:
        otp_targets: list[str] = []
        if payload.otp_channel == "email" and email_norm:
            otp_targets = [email_norm]
        elif payload.otp_channel == "phone" and phone_norm:
            otp_targets = [phone_norm]
        else:
            otp_targets = [t for t in (email_norm, phone_norm) if t]
        _consume_valid_otp(db, targets=otp_targets, otp_code=payload.otp_code)

    citizen_role = db.scalar(select(Role).where(Role.code == RoleCode.PUBLIC_CITIZEN.value))
    if not citizen_role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Default citizen role missing",
        )

    user = User(
        email=email_norm,
        phone_number=phone_norm,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role_id=citizen_role.id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _token_response(user, role_code=citizen_role.code)


@router.post("/otp/request", response_model=OtpRequestResponse)
async def request_otp(payload: OtpRequestPayload, db: Session = Depends(get_db)):
    settings = get_settings()
    now = datetime.now(UTC)
    channel, target = _resolve_target(
        channel=payload.channel,
        email=payload.email,
        phone_number=payload.phone_number,
        identifier=payload.identifier,
    )

    if payload.purpose == "signup" and _find_user_by_target(db, channel, target):
        label = "email address" if channel == "email" else "phone number"
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An account with this {label} is already registered. Please sign in instead.",
        )

    latest = db.scalar(
        select(OtpCode)
        .where(
            (OtpCode.target == target) | (OtpCode.email == target),
            OtpCode.is_used.is_(False),
        )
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
        email=target if channel == "email" else None,
        phone_number=target if channel == "phone" else None,
        channel=channel,
        target=target,
        purpose=payload.purpose,
        code_hash=_hash_otp(target, code),
        expires_at=now + timedelta(seconds=settings.OTP_EXPIRY_SECONDS),
        resend_available_at=now + timedelta(seconds=settings.OTP_RESEND_COOLDOWN_SECONDS),
        last_sent_at=now,
    )
    db.add(otp_row)
    db.commit()

    expiry_minutes = max(1, settings.OTP_EXPIRY_SECONDS // 60)
    if channel == "email":
        delivery = await send_email(
            to_email=target,
            subject="JAN NIDHI — Your One-Time Passcode (OTP)",
            body_text=(
                f"Your JAN NIDHI verification code is: {code}\n\n"
                f"This code expires in {expiry_minutes} minutes. "
                f"You may request another code after {settings.OTP_RESEND_COOLDOWN_SECONDS} seconds."
            ),
            body_html=(
                "<div style=\"font-family:sans-serif;max-width:480px;margin:0 auto;padding:20px;\">"
                "<h2 style=\"color:#102a43;margin-bottom:8px;\">JAN NIDHI Verification Code</h2>"
                "<p style=\"color:#334e68;\">Use this 6-digit One-Time Passcode (OTP) to continue:</p>"
                f"<div style=\"font-size:28px;font-weight:700;letter-spacing:6px;background:#f0f4f8;padding:14px 20px;border-radius:8px;text-align:center;color:#102a43;\">{code}</div>"
                f"<p style=\"color:#627d98;font-size:12px;margin-top:16px;\">Valid for {expiry_minutes} minutes. Never share this code with anyone.</p>"
                "</div>"
            ),
        )
        email_sent = bool(delivery.get("sent"))
        sms_sent = False
    else:
        sms_message = (
            f"JAN NIDHI: Your verification OTP is {code}. "
            f"Valid for {expiry_minutes} minutes. Do not share this code."
        )
        delivery = await send_sms_otp(to_phone=target, otp_code=code, message_text=sms_message)
        sms_sent = bool(delivery.get("sent"))
        email_sent = False

    delivered = email_sent or sms_sent
    allow_preview = settings.ENVIRONMENT in {"development", "test"} or settings.OTP_ALLOW_PREVIEW_FALLBACK

    if not delivered and not allow_preview:
        otp_row.is_used = True
        db.commit()
        reason = str(delivery.get("reason") or "OTP delivery provider is not configured")
        channel_name = "Email" if channel == "email" else "SMS"
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Unable to send {channel_name} OTP: {reason}",
        )

    dev_preview = code if (not delivered and allow_preview) else None
    if delivered:
        message = (
            "OTP sent to your email address."
            if channel == "email"
            else "OTP sent via SMS to your phone number."
        )
    else:
        provider_hint = "SMTP/Resend" if channel == "email" else "SMS provider"
        message = f"OTP generated ({provider_hint} not configured locally; using development preview code)."

    return OtpRequestResponse(
        message=message,
        channel=channel,
        target=target,
        email=target if channel == "email" else None,
        phone_number=target if channel == "phone" else None,
        expires_in_seconds=settings.OTP_EXPIRY_SECONDS,
        resend_cooldown_seconds=settings.OTP_RESEND_COOLDOWN_SECONDS,
        email_sent=email_sent,
        sms_sent=sms_sent,
        delivered=delivered,
        dev_otp_preview=dev_preview,
    )


@router.post("/otp/verify", response_model=TokenResponse)
def verify_otp(payload: OtpVerifyPayload, db: Session = Depends(get_db)):
    channel, target = _resolve_target(
        channel=payload.channel,
        email=payload.email,
        phone_number=payload.phone_number,
        identifier=payload.identifier,
    )
    _consume_valid_otp(db, targets=[target], otp_code=payload.otp_code)

    user = _find_user_by_target(db, channel, target)
    if not user:
        citizen_role = db.scalar(select(Role).where(Role.code == RoleCode.PUBLIC_CITIZEN.value))
        if not citizen_role:
            raise HTTPException(status_code=500, detail="Default citizen role missing")
        default_name = target.split("@")[0] if channel == "email" else f"Citizen {target[-4:]}"
        user = User(
            email=target if channel == "email" else None,
            phone_number=target if channel == "phone" else None,
            full_name=(payload.full_name or "").strip() or default_name,
            password_hash=hash_password(payload.password or secrets.token_urlsafe(24)),
            role_id=citizen_role.id,
            is_active=True,
        )
        db.add(user)
        db.flush()

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled")

    db.commit()
    db.refresh(user)
    return _token_response(user)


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
    return _token_response(user)


@router.get("/me", response_model=UserSummarySchema)
def get_me(current_user: User = Depends(get_current_user)):
    return UserSummarySchema(
        id=current_user.id,
        email=current_user.email,
        phone_number=current_user.phone_number,
        full_name=current_user.full_name,
        role=current_user.role.code,
        is_active=current_user.is_active,
    )

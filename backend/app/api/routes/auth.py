import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import (
    bearer_scheme,
    get_current_user,
    record_audit_log,
    require_permission,
)
from app.core.config import get_settings
from app.core.permissions import PermissionCode, RoleCode
from app.core.security import (
    create_access_token,
    create_mfa_challenge_token,
    create_refresh_token,
    decode_token,
    hash_password,
    mask_aadhaar,
    needs_password_rehash,
    verify_password,
)
from app.database.connection import get_db
from app.models import OtpCode, RevokedToken, Role, User
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    MfaVerifyRequest,
    OtpRequestPayload,
    OtpRequestResponse,
    OtpVerifyPayload,
    PasswordResetPayload,
    ProfileUpdateRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserSummarySchema,
)
from app.services.email_service import send_email
from app.services.email_templates import render_notification_email, render_otp_email
from app.services.rate_limiter import (
    check_login_lockout,
    clear_failed_logins,
    enforce_ip_rate_limit,
    get_client_ip,
    record_failed_login,
)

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


def _resolve_email(*, email: str | None = None, identifier: str | None = None) -> str:
    raw = email or identifier
    if not raw:
        raise HTTPException(status_code=422, detail="Email address is required.")
    return _normalize_email(str(raw))


def _find_user_by_email(db: Session, email_norm: str) -> User | None:
    return db.scalar(select(User).where(func.lower(User.email) == email_norm.lower()))


def _token_response(user: User, role_code: str | None = None) -> TokenResponse:
    resolved_role = role_code or (user.role.code if user.role else RoleCode.PUBLIC_CITIZEN.value)
    tv = int(getattr(user, "token_version", 0))
    return TokenResponse(
        access_token=create_access_token(str(user.id), resolved_role, token_version=tv),
        refresh_token=create_refresh_token(str(user.id), resolved_role, token_version=tv),
        role=resolved_role,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        must_change_password=bool(user.must_change_password),
    )


def _is_admin_mfa_required(settings) -> bool:
    if settings.REQUIRE_ADMIN_MFA is not None:
        return bool(settings.REQUIRE_ADMIN_MFA)
    return settings.ENVIRONMENT != "test"


def _consume_valid_otp(db: Session, *, target: str, otp_code: str) -> OtpCode:
    now = datetime.now(UTC)
    otp_row = db.scalar(
        select(OtpCode)
        .where(
            (OtpCode.target == target) | (func.lower(OtpCode.email) == target),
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


@router.post("/login")
async def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    settings = get_settings()
    if settings.ENVIRONMENT != "test":
        enforce_ip_rate_limit(db, request=request, scope="auth_login", max_requests=25, window_seconds=60.0)
    email_norm = _resolve_email(email=payload.email, identifier=payload.identifier)
    client_ip = get_client_ip(request)
    check_login_lockout(db, email=email_norm, client_ip=client_ip)

    user = _find_user_by_email(db, email_norm)
    if not user or not verify_password(payload.password, user.password_hash):
        failures = record_failed_login(db, email=email_norm, client_ip=client_ip)
        record_audit_log(
            db,
            actor=None,
            actor_email=email_norm,
            action="login_failed",
            resource_type="auth",
            after_state={"attempt_count": failures},
            request=request,
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled")

    clear_failed_logins(db, email=email_norm, client_ip=client_ip)
    if needs_password_rehash(user.password_hash):
        user.password_hash = hash_password(payload.password)

    previous_ip = getattr(user, "last_login_ip", None)
    if previous_ip and previous_ip != client_ip:
        record_audit_log(
            db,
            actor=user,
            action="suspicious_login_new_ip",
            resource_type="auth",
            resource_id=str(user.id),
            before_state={"previous_ip": previous_ip},
            after_state={"new_ip": client_ip},
            request=request,
        )
    user.last_login_ip = client_ip

    role_code = user.role.code if user.role else RoleCode.PUBLIC_CITIZEN.value
    if role_code == RoleCode.SUPER_ADMINISTRATOR.value and _is_admin_mfa_required(settings):
        now = datetime.now(UTC)
        code = f"{secrets.randbelow(900000) + 100000}"
        otp_row = OtpCode(
            email=email_norm,
            channel="email",
            target=email_norm,
            purpose="mfa",
            code_hash=_hash_otp(email_norm, code),
            expires_at=now + timedelta(seconds=settings.OTP_EXPIRY_SECONDS),
            resend_available_at=now + timedelta(seconds=settings.OTP_RESEND_COOLDOWN_SECONDS),
            last_sent_at=now,
        )
        db.add(otp_row)
        record_audit_log(
            db,
            actor=user,
            action="admin_mfa_challenge",
            resource_type="auth",
            resource_id=str(user.id),
            request=request,
        )
        db.commit()

        expiry_minutes = max(1, settings.OTP_EXPIRY_SECONDS // 60)
        body_text, body_html = render_otp_email(
            code=code,
            purpose="mfa",
            expiry_minutes=expiry_minutes,
            cooldown_seconds=settings.OTP_RESEND_COOLDOWN_SECONDS,
        )
        delivery = await send_email(
            to_email=email_norm,
            subject="JAN NIDHI — Super Admin MFA Verification Code",
            body_text=body_text,
            body_html=body_html,
        )
        email_sent = bool(delivery.get("sent"))
        allow_preview = settings.ENVIRONMENT in {"development", "test"} or settings.OTP_ALLOW_PREVIEW_FALLBACK
        if not email_sent and not allow_preview:
            otp_row.is_used = True
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Unable to deliver Super Admin MFA code via email.",
            )
        challenge_token = create_mfa_challenge_token(str(user.id), email_norm)
        return {
            "mfa_required": True,
            "challenge_token": challenge_token,
            "email": email_norm,
            "email_sent": email_sent,
            "message": "Super Admin MFA verification code sent to your email."
            if email_sent
            else "MFA code generated (development preview).",
            "dev_otp_preview": code if (not email_sent and allow_preview) else None,
        }

    record_audit_log(
        db,
        actor=user,
        action="login_success",
        resource_type="auth",
        resource_id=str(user.id),
        request=request,
    )
    db.commit()
    return _token_response(user)


@router.post("/mfa/verify", response_model=TokenResponse)
def verify_admin_mfa(payload: MfaVerifyRequest, request: Request, db: Session = Depends(get_db)):
    decoded = decode_token(payload.challenge_token)
    if not decoded or decoded.get("type") != "mfa_challenge":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired MFA challenge.")
    email_norm = _normalize_email(str(decoded.get("email") or ""))
    _consume_valid_otp(db, target=email_norm, otp_code=payload.otp_code)
    user = db.get(User, UUID(str(decoded.get("sub"))))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account unavailable.")
    record_audit_log(
        db,
        actor=user,
        action="admin_mfa_verified",
        resource_type="auth",
        resource_id=str(user.id),
        request=request,
    )
    db.commit()
    return _token_response(user)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_citizen(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    settings = get_settings()
    if settings.ENVIRONMENT != "test":
        enforce_ip_rate_limit(db, request=request, scope="auth_register", max_requests=15, window_seconds=60.0)
    email_norm = _normalize_email(payload.email)

    if db.scalar(select(User).where(func.lower(User.email) == email_norm)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")

    if payload.otp_code:
        _consume_valid_otp(db, target=email_norm, otp_code=payload.otp_code)

    citizen_role = db.scalar(select(Role).where(Role.code == RoleCode.PUBLIC_CITIZEN.value))
    if not citizen_role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Default citizen role missing",
        )

    user = User(
        email=email_norm,
        full_name=payload.full_name.strip(),
        dob=payload.dob,
        aadhaar_number=mask_aadhaar(payload.aadhaar_number),
        photo_data=payload.photo_data,
        password_hash=hash_password(payload.password),
        role_id=citizen_role.id,
        is_active=True,
    )
    db.add(user)
    db.flush()
    record_audit_log(
        db,
        actor=user,
        action="citizen_registered",
        resource_type="user",
        resource_id=str(user.id),
        request=request,
    )
    db.commit()
    db.refresh(user)
    return _token_response(user, role_code=citizen_role.code)


@router.post("/otp/request", response_model=OtpRequestResponse)
async def request_otp(payload: OtpRequestPayload, db: Session = Depends(get_db)):
    settings = get_settings()
    now = datetime.now(UTC)
    target = _resolve_email(email=payload.email, identifier=payload.identifier)

    if payload.purpose == "signup" and _find_user_by_email(db, target):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address is already registered. Please sign in instead.",
        )

    if payload.purpose == "reset" and not _find_user_by_email(db, target):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No account found with this email address.",
        )

    latest = db.scalar(
        select(OtpCode)
        .where(
            (OtpCode.target == target) | (func.lower(OtpCode.email) == target),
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
        email=target,
        channel="email",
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
    body_text, body_html = render_otp_email(
        code=code,
        purpose=payload.purpose,
        expiry_minutes=expiry_minutes,
        cooldown_seconds=settings.OTP_RESEND_COOLDOWN_SECONDS,
    )
    delivery = await send_email(
        to_email=target,
        subject="JAN NIDHI — Your One-Time Passcode (OTP)",
        body_text=body_text,
        body_html=body_html,
    )
    email_sent = bool(delivery.get("sent"))
    allow_preview = settings.ENVIRONMENT in {"development", "test"} or settings.OTP_ALLOW_PREVIEW_FALLBACK

    if not email_sent and not allow_preview:
        otp_row.is_used = True
        db.commit()
        reason = str(delivery.get("reason") or "Email OTP delivery provider is not configured")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Unable to send Email OTP: {reason}",
        )

    dev_preview = code if (not email_sent and allow_preview) else None
    if email_sent:
        message = "OTP sent to your email address."
    else:
        detail_hint = str(delivery.get("reason") or "SMTP/Resend not fully configured locally")
        message = f"OTP generated (using development preview code; {detail_hint})."

    return OtpRequestResponse(
        message=message,
        channel="email",
        target=target,
        email=target,
        expires_in_seconds=settings.OTP_EXPIRY_SECONDS,
        resend_cooldown_seconds=settings.OTP_RESEND_COOLDOWN_SECONDS,
        email_sent=email_sent,
        delivered=email_sent,
        dev_otp_preview=dev_preview,
    )


@router.post("/otp/verify", response_model=TokenResponse)
def verify_otp(payload: OtpVerifyPayload, db: Session = Depends(get_db)):
    target = _resolve_email(email=payload.email, identifier=payload.identifier)
    _consume_valid_otp(db, target=target, otp_code=payload.otp_code)

    user = _find_user_by_email(db, target)
    if not user:
        citizen_role = db.scalar(select(Role).where(Role.code == RoleCode.PUBLIC_CITIZEN.value))
        if not citizen_role:
            raise HTTPException(status_code=500, detail="Default citizen role missing")
        default_name = target.split("@")[0]
        user = User(
            email=target,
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


@router.post("/password/reset")
def reset_password(payload: PasswordResetPayload, request: Request, db: Session = Depends(get_db)):
    target = _normalize_email(payload.email)
    user = _find_user_by_email(db, target)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No account found with this email address.")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is disabled")

    _consume_valid_otp(db, target=target, otp_code=payload.otp_code)
    user.password_hash = hash_password(payload.new_password)
    user.must_change_password = False
    user.token_version = int(getattr(user, "token_version", 0)) + 1
    record_audit_log(
        db,
        actor=user,
        action="password_reset",
        resource_type="auth",
        resource_id=str(user.id),
        request=request,
    )
    db.commit()
    return {"message": "Password reset successfully. You can now sign in with your new password."}


@router.post("/logout")
def logout(
    request: Request,
    payload: LogoutRequest | None = None,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    for raw_tok in (
        credentials.credentials if credentials else None,
        payload.refresh_token if payload else None,
    ):
        if not raw_tok:
            continue
        dec = decode_token(raw_tok)
        if dec and dec.get("jti"):
            jti = str(dec["jti"])
            if not db.scalar(select(RevokedToken).where(RevokedToken.jti == jti)):
                exp_ts = dec.get("exp")
                exp_dt = (
                    datetime.fromtimestamp(float(exp_ts), tz=UTC)
                    if exp_ts
                    else datetime.now(UTC) + timedelta(days=7)
                )
                db.add(RevokedToken(jti=jti, user_id=current_user.id, expires_at=exp_dt))
    record_audit_log(
        db,
        actor=current_user,
        action="logout",
        resource_type="auth",
        resource_id=str(current_user.id),
        request=request,
    )
    db.commit()
    return {"message": "Signed out and session invalidated."}


@router.post("/send-credentials")
async def send_login_credentials_email(
    recipient_email: str,
    _: User = Depends(require_permission(PermissionCode.MANAGE_SYSTEM_CONFIG)),
):
    """Send portal onboarding notice without exposing plaintext secrets."""
    settings = get_settings()
    body, body_html = render_notification_email(
        badge="Admin Access",
        title="JAN NIDHI Platform Access Notice",
        subtitle="Use the JAN NIDHI portal to sign in via MFA/OTP.",
        message="For security, passwords are never transmitted in this notice. Contact your Super Administrator or use Password Reset if needed.",
        details={
            "Login Portal": "/#/login",
            "Configured Admin Email": settings.ADMIN_BOOTSTRAP_EMAIL,
        },
    )
    res = await send_email(
        to_email=recipient_email,
        subject="JAN NIDHI — Platform Access Notice",
        body_text=body,
        body_html=body_html,
    )
    return {"recipient": recipient_email, **res}


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    decoded = decode_token(payload.refresh_token)
    if not decoded or decoded.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    jti = decoded.get("jti")
    if jti and db.scalar(select(RevokedToken).where(RevokedToken.jti == str(jti))):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has been revoked")
    user = db.get(User, UUID(str(decoded.get("sub"))))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account unavailable")
    token_ver = decoded.get("tv")
    if token_ver is not None and int(token_ver) != int(getattr(user, "token_version", 0)):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session invalidated; please sign in again")
    return _token_response(user)


def _serialize_user_summary(user: User) -> UserSummarySchema:
    return UserSummarySchema(
        id=user.id,
        email=user.email,
        phone_number=user.phone_number,
        full_name=user.full_name,
        dob=user.dob,
        aadhaar_number=user.aadhaar_number,
        photo_data=user.photo_data,
        state_name=user.state_name,
        district_name=user.district_name,
        block_name=user.block_name,
        city_municipality=user.city_municipality,
        village_panchayat=user.village_panchayat,
        ward_number=user.ward_number,
        preferred_language=user.preferred_language or "English",
        role=user.role.code,
        is_active=user.is_active,
        must_change_password=bool(user.must_change_password),
        created_at=user.created_at.isoformat() if user.created_at else None,
    )


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.must_change_password:
        if not payload.current_password or not verify_password(payload.current_password, current_user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect.",
            )
    current_user.password_hash = hash_password(payload.new_password)
    current_user.must_change_password = False
    current_user.token_version = int(getattr(current_user, "token_version", 0)) + 1
    record_audit_log(
        db,
        actor=current_user,
        action="change_password",
        resource_type="auth",
        resource_id=str(current_user.id),
        request=request,
    )
    db.commit()
    db.refresh(current_user)
    return _token_response(current_user)


@router.get("/me", response_model=UserSummarySchema)
def get_me(current_user: User = Depends(get_current_user)):
    return _serialize_user_summary(current_user)


@router.patch("/me", response_model=UserSummarySchema)
def update_me(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.phone_number is not None:
        phone_clean = payload.phone_number.strip() or None
        if phone_clean and phone_clean != current_user.phone_number:
            dup = db.scalar(select(User).where(User.phone_number == phone_clean, User.id != current_user.id))
            if dup:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Mobile number is already registered")
        current_user.phone_number = phone_clean
    if payload.photo_data is not None:
        current_user.photo_data = payload.photo_data.strip() or None
    for attr in (
        "state_name",
        "district_name",
        "block_name",
        "city_municipality",
        "village_panchayat",
        "ward_number",
    ):
        val = getattr(payload, attr)
        if val is not None:
            setattr(current_user, attr, val.strip() or None)
    if payload.preferred_language is not None and payload.preferred_language.strip():
        current_user.preferred_language = payload.preferred_language.strip()

    db.commit()
    db.refresh(current_user)
    return _serialize_user_summary(current_user)

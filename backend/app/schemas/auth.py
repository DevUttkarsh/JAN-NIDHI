from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, model_validator

from app.schemas.common import ORMBaseSchema


class LoginRequest(BaseModel):
    identifier: EmailStr | None = None
    email: EmailStr | None = None
    password: str = Field(min_length=6)

    @model_validator(mode="after")
    def require_email(self):
        if not (self.email or self.identifier):
            raise ValueError("Provide an email address.")
        return self


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=180)
    password: str = Field(min_length=8)
    otp_code: str | None = Field(default=None, min_length=6, max_length=6, pattern="^\\d{6}$")


class OtpRequestPayload(BaseModel):
    channel: Literal["email"] = "email"
    email: EmailStr | None = None
    identifier: EmailStr | None = None
    full_name: str | None = Field(default=None, max_length=180)
    purpose: str = Field(default="login", pattern="^(login|signup|reset)$")

    @model_validator(mode="after")
    def require_email(self):
        if not (self.email or self.identifier):
            raise ValueError("Provide an email address to receive the OTP.")
        return self


class OtpVerifyPayload(BaseModel):
    channel: Literal["email"] = "email"
    email: EmailStr | None = None
    identifier: EmailStr | None = None
    otp_code: str = Field(min_length=6, max_length=6, pattern="^\\d{6}$")
    full_name: str | None = Field(default=None, max_length=180)
    password: str | None = Field(default=None, min_length=8)

    @model_validator(mode="after")
    def require_email(self):
        if not (self.email or self.identifier):
            raise ValueError("Provide an email address.")
        return self


class OtpRequestResponse(BaseModel):
    message: str
    channel: Literal["email"] = "email"
    target: str
    email: EmailStr
    expires_in_seconds: int
    resend_cooldown_seconds: int
    email_sent: bool = False
    delivered: bool = False
    dev_otp_preview: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    user_id: UUID
    email: EmailStr | None = None
    full_name: str


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordResetPayload(BaseModel):
    email: EmailStr
    otp_code: str = Field(min_length=6, max_length=6, pattern="^\\d{6}$")
    new_password: str = Field(min_length=8)


class UserSummarySchema(ORMBaseSchema):
    id: UUID
    email: EmailStr | None = None
    full_name: str
    role: str
    is_active: bool

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, model_validator

from app.schemas.common import ORMBaseSchema


class LoginRequest(BaseModel):
    identifier: str | None = Field(default=None, min_length=3, max_length=255)
    email: EmailStr | None = None
    phone_number: str | None = Field(default=None, max_length=32)
    password: str = Field(min_length=6)

    @model_validator(mode="after")
    def require_identity(self):
        if not (self.identifier or self.email or self.phone_number):
            raise ValueError("Provide an email address or phone number.")
        return self


class RegisterRequest(BaseModel):
    email: EmailStr | None = None
    phone_number: str | None = Field(default=None, max_length=32)
    full_name: str = Field(min_length=2, max_length=180)
    password: str = Field(min_length=8)
    otp_code: str | None = Field(default=None, min_length=6, max_length=6, pattern="^\\d{6}$")
    otp_channel: Literal["email", "phone"] | None = None

    @model_validator(mode="after")
    def require_contact(self):
        if not (self.email or self.phone_number):
            raise ValueError("Provide either an email address or a phone number.")
        return self


class OtpRequestPayload(BaseModel):
    channel: Literal["email", "phone"] | None = None
    email: EmailStr | None = None
    phone_number: str | None = Field(default=None, max_length=32)
    identifier: str | None = Field(default=None, max_length=255)
    full_name: str | None = Field(default=None, max_length=180)
    purpose: str = Field(default="login", pattern="^(login|signup)$")

    @model_validator(mode="after")
    def require_target(self):
        if not (self.email or self.phone_number or self.identifier):
            raise ValueError("Provide an email address or phone number to receive the OTP.")
        return self


class OtpVerifyPayload(BaseModel):
    channel: Literal["email", "phone"] | None = None
    email: EmailStr | None = None
    phone_number: str | None = Field(default=None, max_length=32)
    identifier: str | None = Field(default=None, max_length=255)
    otp_code: str = Field(min_length=6, max_length=6, pattern="^\\d{6}$")
    full_name: str | None = Field(default=None, max_length=180)
    password: str | None = Field(default=None, min_length=8)

    @model_validator(mode="after")
    def require_target(self):
        if not (self.email or self.phone_number or self.identifier):
            raise ValueError("Provide an email address or phone number.")
        return self


class OtpRequestResponse(BaseModel):
    message: str
    channel: Literal["email", "phone"]
    target: str
    email: EmailStr | None = None
    phone_number: str | None = None
    expires_in_seconds: int
    resend_cooldown_seconds: int
    email_sent: bool = False
    sms_sent: bool = False
    delivered: bool = False
    dev_otp_preview: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    user_id: UUID
    email: EmailStr | None = None
    phone_number: str | None = None
    full_name: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UserSummarySchema(ORMBaseSchema):
    id: UUID
    email: EmailStr | None = None
    phone_number: str | None = None
    full_name: str
    role: str
    is_active: bool

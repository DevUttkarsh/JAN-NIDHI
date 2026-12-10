from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

from app.core.security import validate_password_strength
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
    dob: str | None = Field(default=None, max_length=20)
    aadhaar_number: str | None = Field(default=None, max_length=20)
    photo_data: str | None = Field(default=None, max_length=250000)

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, v: str) -> str:
        return validate_password_strength(v)

    @model_validator(mode="after")
    def validate_citizen_kyc(self):
        if self.aadhaar_number is not None:
            cleaned = self.aadhaar_number.strip().replace(" ", "").replace("-", "")
            if cleaned == "":
                self.aadhaar_number = None
            elif not (cleaned.isdigit() and len(cleaned) == 12):
                raise ValueError("Aadhaar number must be exactly 12 digits.")
            else:
                self.aadhaar_number = cleaned
        if self.dob is not None and not self.dob.strip():
            self.dob = None
        if self.photo_data is not None and not self.photo_data.strip():
            self.photo_data = None
        return self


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
    must_change_password: bool = False


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordResetPayload(BaseModel):
    email: EmailStr
    otp_code: str = Field(min_length=6, max_length=6, pattern="^\\d{6}$")
    new_password: str = Field(min_length=8)

    @field_validator("new_password")
    @classmethod
    def check_new_password_strength(cls, v: str) -> str:
        return validate_password_strength(v)


class ChangePasswordRequest(BaseModel):
    current_password: str | None = None
    new_password: str = Field(min_length=8)

    @field_validator("new_password")
    @classmethod
    def check_changed_password_strength(cls, v: str) -> str:
        return validate_password_strength(v)


class MfaVerifyRequest(BaseModel):
    challenge_token: str = Field(min_length=16)
    otp_code: str = Field(min_length=6, max_length=6, pattern="^\\d{6}$")


class LogoutRequest(BaseModel):
    refresh_token: str | None = None


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=180)
    phone_number: str | None = Field(default=None, max_length=32)
    photo_data: str | None = Field(default=None, max_length=250000)
    state_name: str | None = Field(default=None, max_length=120)
    district_name: str | None = Field(default=None, max_length=120)
    block_name: str | None = Field(default=None, max_length=120)
    city_municipality: str | None = Field(default=None, max_length=160)
    village_panchayat: str | None = Field(default=None, max_length=160)
    ward_number: str | None = Field(default=None, max_length=40)
    preferred_language: str | None = Field(default=None, max_length=32)


class UserSummarySchema(ORMBaseSchema):
    id: UUID
    email: EmailStr | None = None
    phone_number: str | None = None
    full_name: str
    dob: str | None = None
    aadhaar_number: str | None = None
    photo_data: str | None = None
    state_name: str | None = None
    district_name: str | None = None
    block_name: str | None = None
    city_municipality: str | None = None
    village_panchayat: str | None = None
    ward_number: str | None = None
    preferred_language: str = "English"
    role: str
    is_active: bool
    must_change_password: bool = False
    created_at: str | None = None

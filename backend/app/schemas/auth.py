from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMBaseSchema


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=180)
    password: str = Field(min_length=8)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    user_id: UUID
    email: EmailStr
    full_name: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UserSummarySchema(ORMBaseSchema):
    id: UUID
    email: EmailStr
    full_name: str
    role: str
    is_active: bool

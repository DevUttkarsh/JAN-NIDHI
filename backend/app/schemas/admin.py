from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.security import validate_password_strength, validate_public_http_url


class AdminUserCreateRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=180)
    password: str | None = Field(default=None, min_length=8)
    role_code: str

    @field_validator("password")
    @classmethod
    def check_admin_user_password(cls, v: str | None) -> str | None:
        if v is not None and v.strip():
            return validate_password_strength(v)
        return v


class AdminUserRoleUpdateRequest(BaseModel):
    role_code: str
    is_active: bool | None = None


class SourceCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=3, max_length=200)
    source_type: str
    base_url: str
    dataset_categories: list[str] = Field(default_factory=list)
    integration_status: str = "pending_authorization"
    update_frequency: str | None = None
    coverage_limitations: str | None = None

    @field_validator("base_url")
    @classmethod
    def check_base_url_ssrf(cls, v: str) -> str:
        return validate_public_http_url(v)


class ConnectorUpdateRequest(BaseModel):
    is_enabled: bool | None = None
    schedule_cron: str | None = None
    config_json: dict | None = None


class VerificationCreateRequest(BaseModel):
    entity_type: str = Field(pattern="^(project|expenditure|fund_release|fund_sanction|document)$")
    entity_id: UUID
    new_status: str = Field(pattern="^(verified|flagged|under_review|unverified)$")
    review_notes: str = Field(min_length=3, max_length=2000)
    discrepancy_flag: bool = False


class FeedbackModerationRequest(BaseModel):
    status: str = Field(pattern="^(submitted|under_review|resolved|closed)$")
    admin_response: str | None = None


class PlatformSettingUpdateRequest(BaseModel):
    value_json: dict
    description: str | None = None


class AdminDepartmentCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=220)
    code: str | None = None
    government_level_code: str
    state_code: str | None = None
    description: str | None = None


class AdminSchemeCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    scheme_code: str | None = None
    department_id: UUID
    government_level_code: str
    state_code: str | None = None
    geographical_coverage: str = "All India"
    description: str | None = None
    financial_year_label: str | None = None

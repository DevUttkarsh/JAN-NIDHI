from enum import StrEnum


class RoleCode(StrEnum):
    """Four least-privilege platform roles defined in JAN NIDHI specification."""

    PUBLIC_CITIZEN = "public_citizen"
    DATA_REVIEWER = "data_reviewer"
    DATA_ADMINISTRATOR = "data_administrator"
    SUPER_ADMINISTRATOR = "super_administrator"


class PermissionCode(StrEnum):
    """Granular RBAC permissions enforced across API routes."""

    READ_PUBLIC = "read:public"
    USE_ASSISTANT = "use:assistant"
    SUBMIT_FEEDBACK = "submit:feedback"

    REVIEW_RECORDS = "review:records"
    FLAG_INCONSISTENCIES = "flag:inconsistencies"
    VERIFY_DOCUMENTS = "verify:documents"
    ADD_REVIEW_NOTES = "add:review_notes"
    VIEW_QUALITY_REPORTS = "view:quality_reports"

    MANAGE_CONNECTORS = "manage:connectors"
    RUN_SYNC = "run:sync"
    MANAGE_RECORDS = "manage:records"
    UPLOAD_DOCUMENTS = "upload:documents"
    MODERATE_FEEDBACK = "moderate:feedback"

    MANAGE_USERS = "manage:users"
    MANAGE_ROLES = "manage:roles"
    MANAGE_SOURCES = "manage:sources"
    MANAGE_SYSTEM_CONFIG = "manage:system_config"
    VIEW_AUDIT_LOGS = "view:audit_logs"


ROLE_PERMISSIONS: dict[RoleCode, set[PermissionCode]] = {
    RoleCode.PUBLIC_CITIZEN: {
        PermissionCode.READ_PUBLIC,
        PermissionCode.USE_ASSISTANT,
        PermissionCode.SUBMIT_FEEDBACK,
    },
    RoleCode.DATA_REVIEWER: {
        PermissionCode.READ_PUBLIC,
        PermissionCode.USE_ASSISTANT,
        PermissionCode.SUBMIT_FEEDBACK,
        PermissionCode.REVIEW_RECORDS,
        PermissionCode.FLAG_INCONSISTENCIES,
        PermissionCode.VERIFY_DOCUMENTS,
        PermissionCode.ADD_REVIEW_NOTES,
        PermissionCode.VIEW_QUALITY_REPORTS,
    },
    RoleCode.DATA_ADMINISTRATOR: {
        PermissionCode.READ_PUBLIC,
        PermissionCode.USE_ASSISTANT,
        PermissionCode.SUBMIT_FEEDBACK,
        PermissionCode.REVIEW_RECORDS,
        PermissionCode.FLAG_INCONSISTENCIES,
        PermissionCode.VERIFY_DOCUMENTS,
        PermissionCode.ADD_REVIEW_NOTES,
        PermissionCode.VIEW_QUALITY_REPORTS,
        PermissionCode.MANAGE_CONNECTORS,
        PermissionCode.RUN_SYNC,
        PermissionCode.MANAGE_RECORDS,
        PermissionCode.UPLOAD_DOCUMENTS,
        PermissionCode.MODERATE_FEEDBACK,
    },
    RoleCode.SUPER_ADMINISTRATOR: set(PermissionCode),
}


def has_permission(role_code: str, permission: PermissionCode) -> bool:
    """Check whether a role string grants the requested permission."""
    try:
        role = RoleCode(role_code)
    except ValueError:
        return False
    return permission in ROLE_PERMISSIONS.get(role, set())

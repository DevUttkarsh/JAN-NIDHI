from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from app.core.config import get_settings
from app.services import email_service
from app.services.email_templates import (
    render_feedback_confirmation_email,
    render_notification_email,
    render_otp_email,
)


def test_email_templates_brand_and_escaping():
    text, html = render_otp_email(code="482910", purpose="signup", expiry_minutes=5, cooldown_seconds=60)
    assert "482910" in text
    assert "482910" in html
    assert "JAN NIDHI" in html
    assert "#091b2c" in html

    fb_text, fb_html = render_feedback_confirmation_email(
        citizen_name="<script>alert(1)</script>Aarav",
        subject="Road delay",
        category="grievance",
        feedback_id="fb-123",
    )
    assert "fb-123" in fb_text
    assert "<script>" not in fb_html
    assert "&lt;script&gt;" in fb_html

    n_text, n_html = render_notification_email(
        badge="Alert",
        title="System Update",
        subtitle="Sub",
        message="Details here",
        details={"Key": "Value"},
    )
    assert "Key: Value" in n_text
    assert "Value" in n_html


@pytest.mark.asyncio
async def test_send_email_uses_brevo_when_configured(monkeypatch):
    monkeypatch.setenv("BREVO_API_KEY", "xkeysib-test-key")
    monkeypatch.setenv("BREVO_SENDER_NAME", "JAN NIDHI")
    monkeypatch.setenv("BREVO_SENDER_EMAIL", "noreply@jannidhi.org")
    get_settings.cache_clear()

    mock_brevo = AsyncMock(return_value={"sent": True, "provider": "brevo", "message_id": "<msg-1>"})
    with patch.object(email_service, "_send_via_brevo", mock_brevo):
        result = await email_service.send_email(
            to_email="citizen@example.com",
            subject="Test OTP",
            body_text="Your OTP is 123456",
            body_html="<p>123456</p>",
        )

    assert result["sent"] is True
    assert result["provider"] == "brevo"
    mock_brevo.assert_awaited_once()
    get_settings.cache_clear()


def test_send_brevo_sdk_sync_invokes_transactional_api():
    captured = {}

    class FakeApiInstance:
        def send_transac_email(self, payload):
            captured["payload"] = payload
            return SimpleNamespace(message_id="<brevo-msg-99>")

    fake_sdk = SimpleNamespace(
        Configuration=lambda: SimpleNamespace(api_key={}),
        ApiClient=lambda cfg: cfg,
        TransactionalEmailsApi=lambda client: FakeApiInstance(),
        SendSmtpEmail=lambda **kwargs: kwargs,
    )
    fake_rest = SimpleNamespace(ApiException=Exception)

    with patch.dict("sys.modules", {"sib_api_v3_sdk": fake_sdk, "sib_api_v3_sdk.rest": fake_rest}):
        res = email_service._send_brevo_sdk_sync(
            api_key="xkeysib-123",
            sender_name="JAN NIDHI",
            sender_email="noreply@jannidhi.org",
            to_email="user@example.com",
            subject="Hello",
            body_text="Plain",
            body_html="<p>Html</p>",
        )

    assert res["sent"] is True
    assert res["provider"] == "brevo"
    assert res["message_id"] == "<brevo-msg-99>"
    assert captured["payload"]["to"] == [{"email": "user@example.com"}]
    assert captured["payload"]["sender"] == {"name": "JAN NIDHI", "email": "noreply@jannidhi.org"}

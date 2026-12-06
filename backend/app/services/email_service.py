import smtplib
from email.message import EmailMessage

import httpx

from app.core.config import get_settings
from app.core.logging import logger


async def send_email(to_email: str, subject: str, body_text: str) -> dict[str, str | bool]:
    """Send an email via Resend API or SMTP when configured, otherwise report unconfigured."""
    settings = get_settings()

    if settings.RESEND_API_KEY:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}"},
                json={
                    "from": settings.SMTP_FROM,
                    "to": [to_email],
                    "subject": subject,
                    "text": body_text,
                },
            )
            if resp.status_code in {200, 201}:
                return {"sent": True, "provider": "resend"}
            logger.warning("Resend delivery failed (%s): %s", resp.status_code, resp.text)

    if settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM
        msg["To"] = to_email
        msg.set_content(body_text)
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return {"sent": True, "provider": "smtp"}

    logger.info("Email delivery skipped (SMTP/RESEND not configured). To=%s Subject=%s", to_email, subject)
    return {
        "sent": False,
        "provider": "none",
        "reason": "SMTP_HOST/SMTP_USER/SMTP_PASSWORD or RESEND_API_KEY not configured",
    }

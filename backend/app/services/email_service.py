import asyncio
import smtplib
from email.message import EmailMessage

import httpx

from app.core.config import get_settings
from app.core.logging import logger


def _send_smtp_sync(
    *,
    host: str,
    port: int,
    user: str,
    password: str,
    from_addr: str,
    to_email: str,
    subject: str,
    body_text: str,
    body_html: str | None,
    use_tls: bool,
    use_ssl: bool,
) -> None:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = to_email
    msg.set_content(body_text)
    if body_html:
        msg.add_alternative(body_html, subtype="html")

    if use_ssl or port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=15) as server:
            server.login(user, password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=15) as server:
            if use_tls:
                server.starttls()
            server.login(user, password)
            server.send_message(msg)


async def send_email(
    to_email: str,
    subject: str,
    body_text: str,
    *,
    body_html: str | None = None,
) -> dict[str, str | bool]:
    """Send an email via Resend API or SMTP when configured, catching errors cleanly."""
    settings = get_settings()
    errors: list[str] = []

    if settings.RESEND_API_KEY:
        try:
            payload: dict[str, object] = {
                "from": settings.SMTP_FROM,
                "to": [to_email],
                "subject": subject,
                "text": body_text,
            }
            if body_html:
                payload["html"] = body_html
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    "https://api.resend.com/emails",
                    headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}"},
                    json=payload,
                )
            if resp.status_code in {200, 201}:
                return {"sent": True, "provider": "resend"}
            err = f"Resend HTTP {resp.status_code}: {resp.text[:200]}"
            logger.warning("Resend delivery failed: %s", err)
            errors.append(err)
        except Exception as exc:  # noqa: BLE001
            err = f"Resend error: {exc}"
            logger.warning("Resend exception: %s", exc)
            errors.append(err)

    if settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD:
        try:
            await asyncio.to_thread(
                _send_smtp_sync,
                host=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                user=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD,
                from_addr=settings.SMTP_FROM or settings.SMTP_USER,
                to_email=to_email,
                subject=subject,
                body_text=body_text,
                body_html=body_html,
                use_tls=settings.SMTP_USE_TLS,
                use_ssl=settings.SMTP_USE_SSL,
            )
            return {"sent": True, "provider": "smtp"}
        except Exception as exc:  # noqa: BLE001
            err = f"SMTP error: {exc}"
            logger.warning("SMTP delivery failed: %s", exc)
            errors.append(err)

    if errors:
        return {
            "sent": False,
            "provider": "error",
            "reason": "; ".join(errors),
        }

    logger.info("Email delivery skipped (SMTP/RESEND not configured). To=%s Subject=%s", to_email, subject)
    return {
        "sent": False,
        "provider": "none",
        "reason": "SMTP_HOST/SMTP_USER/SMTP_PASSWORD or RESEND_API_KEY not configured",
    }

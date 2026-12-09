import asyncio
import smtplib
from email.message import EmailMessage

import httpx

from app.core.config import get_settings
from app.core.logging import logger


def _send_brevo_sdk_sync(
    *,
    api_key: str,
    sender_name: str,
    sender_email: str,
    to_email: str,
    subject: str,
    body_text: str,
    body_html: str | None,
) -> dict[str, str | bool]:
    """Send transactional email using Brevo's official sib_api_v3_sdk."""
    import sib_api_v3_sdk
    from sib_api_v3_sdk.rest import ApiException

    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key["api-key"] = api_key
    api_client = sib_api_v3_sdk.ApiClient(configuration)
    api_instance = sib_api_v3_sdk.TransactionalEmailsApi(api_client)

    email_payload = sib_api_v3_sdk.SendSmtpEmail(
        to=[{"email": to_email}],
        sender={"name": sender_name, "email": sender_email},
        subject=subject,
        text_content=body_text,
        html_content=body_html or body_text,
    )
    try:
        response = api_instance.send_transac_email(email_payload)
        message_id = getattr(response, "message_id", "") or ""
        return {"sent": True, "provider": "brevo", "message_id": str(message_id)}
    except ApiException as exc:
        raise RuntimeError(f"Brevo SDK ApiException ({exc.status}): {exc.reason}") from exc


async def _send_via_brevo(
    *,
    api_key: str,
    sender_name: str,
    sender_email: str,
    to_email: str,
    subject: str,
    body_text: str,
    body_html: str | None,
) -> dict[str, str | bool]:
    """Send via Brevo sib_api_v3_sdk when installed, falling back to Brevo REST v3 via httpx."""
    try:
        return await asyncio.to_thread(
            _send_brevo_sdk_sync,
            api_key=api_key,
            sender_name=sender_name,
            sender_email=sender_email,
            to_email=to_email,
            subject=subject,
            body_text=body_text,
            body_html=body_html,
        )
    except ImportError:
        payload: dict[str, object] = {
            "sender": {"name": sender_name, "email": sender_email},
            "to": [{"email": to_email}],
            "subject": subject,
            "textContent": body_text,
            "htmlContent": body_html or body_text,
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={
                    "api-key": api_key,
                    "accept": "application/json",
                    "content-type": "application/json",
                },
                json=payload,
            )
        if resp.status_code in {200, 201, 202}:
            data = resp.json() if resp.content else {}
            return {
                "sent": True,
                "provider": "brevo",
                "message_id": str(data.get("messageId", "")),
            }
        raise RuntimeError(f"Brevo HTTP {resp.status_code}: {resp.text[:200]}") from None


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
    """Send an email via Brevo API v3, Resend API, or SMTP when configured."""
    settings = get_settings()
    errors: list[str] = []

    brevo_key = (settings.BREVO_API_KEY or "").strip()
    if brevo_key:
        try:
            sender_email = (settings.BREVO_SENDER_EMAIL or settings.SMTP_FROM or "noreply@jannidhi.org").strip()
            sender_name = (settings.BREVO_SENDER_NAME or "JAN NIDHI").strip()
            return await _send_via_brevo(
                api_key=brevo_key,
                sender_name=sender_name,
                sender_email=sender_email,
                to_email=to_email,
                subject=subject,
                body_text=body_text,
                body_html=body_html,
            )
        except Exception as exc:  # noqa: BLE001
            err = f"Brevo error: {exc}"
            logger.warning("Brevo delivery failed: %s", err)
            errors.append(err)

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

    smtp_password = (settings.SMTP_PASSWORD or "").strip()
    smtp_host = (settings.SMTP_HOST or "").strip()
    smtp_port = settings.SMTP_PORT or 587
    smtp_use_tls = settings.SMTP_USE_TLS
    if smtp_password.startswith("xsmtpsib-") and not smtp_host:
        smtp_host = "smtp-relay.brevo.com"
        smtp_use_tls = True

    smtp_user = (settings.SMTP_USER or "").strip()

    if smtp_host and smtp_password and not smtp_user:
        err = (
            "SMTP_USER is required alongside SMTP_PASSWORD "
            "(for Brevo SMTP keys, set SMTP_USER to your Brevo SMTP login such as <id>@smtp-brevo.com)"
        )
        logger.warning("SMTP configuration incomplete: %s", err)
        errors.append(err)
    elif smtp_host and smtp_user and smtp_password:
        try:
            await asyncio.to_thread(
                _send_smtp_sync,
                host=smtp_host,
                port=smtp_port,
                user=smtp_user,
                password=smtp_password,
                from_addr=settings.SMTP_FROM or smtp_user,
                to_email=to_email,
                subject=subject,
                body_text=body_text,
                body_html=body_html,
                use_tls=smtp_use_tls,
                use_ssl=settings.SMTP_USE_SSL,
            )
            return {"sent": True, "provider": "smtp"}
        except Exception as exc:  # noqa: BLE001
            err = f"SMTP error: {exc}"
            logger.warning("SMTP delivery failed: %s", err)
            errors.append(err)

    if errors:
        return {
            "sent": False,
            "provider": "error",
            "reason": "; ".join(errors),
        }

    logger.info("Email delivery skipped (BREVO/SMTP/RESEND not configured). To=%s Subject=%s", to_email, subject)
    return {
        "sent": False,
        "provider": "none",
        "reason": "BREVO_API_KEY, SMTP credentials, or RESEND_API_KEY not configured",
    }

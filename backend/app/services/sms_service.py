import re

import httpx

from app.core.config import get_settings
from app.core.logging import logger

E164_RE = re.compile(r"^\+[1-9]\d{7,14}$")


def normalize_phone_number(raw: str) -> str:
    """Normalize Indian 10-digit or international phone numbers into E.164 format."""
    cleaned = re.sub(r"[\s\-\(\)\.]+", "", raw.strip())
    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]

    if cleaned.startswith("+"):
        digits = "+" + re.sub(r"\D", "", cleaned[1:])
    else:
        digits_only = re.sub(r"\D", "", cleaned)
        if len(digits_only) == 10:
            digits = f"+91{digits_only}"
        elif len(digits_only) == 11 and digits_only.startswith("0"):
            digits = f"+91{digits_only[1:]}"
        elif 11 <= len(digits_only) <= 15:
            digits = f"+{digits_only}"
        else:
            digits = digits_only

    if not E164_RE.match(digits):
        raise ValueError("Enter a valid mobile number (e.g. +919876543210 or 10-digit Indian mobile number).")
    return digits


def _resolve_sms_provider(settings) -> str:
    if settings.SMS_PROVIDER != "auto":
        return settings.SMS_PROVIDER
    if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_FROM_NUMBER:
        return "twilio"
    if settings.FAST2SMS_API_KEY:
        return "fast2sms"
    if settings.MSG91_AUTH_KEY:
        return "msg91"
    if settings.SMS_WEBHOOK_URL:
        return "webhook"
    return "none"


async def send_sms_otp(to_phone: str, otp_code: str, message_text: str) -> dict[str, str | bool]:
    """Send an SMS OTP via Twilio, Fast2SMS, MSG91, or a configured SMS webhook."""
    settings = get_settings()
    provider = _resolve_sms_provider(settings)

    if provider == "twilio":
        if not (settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_FROM_NUMBER):
            return {"sent": False, "provider": "twilio", "reason": "Twilio credentials incomplete"}
        url = f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Messages.json"
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    url,
                    auth=(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN),
                    data={
                        "To": to_phone,
                        "From": settings.TWILIO_FROM_NUMBER,
                        "Body": message_text,
                    },
                )
            if 200 <= resp.status_code < 300:
                return {"sent": True, "provider": "twilio"}
            err = f"Twilio HTTP {resp.status_code}: {resp.text[:200]}"
            logger.warning("Twilio SMS failed: %s", err)
            return {"sent": False, "provider": "twilio", "reason": err}
        except Exception as exc:  # noqa: BLE001
            logger.warning("Twilio SMS exception: %s", exc)
            return {"sent": False, "provider": "twilio", "reason": f"Twilio error: {exc}"}

    if provider == "fast2sms":
        if not settings.FAST2SMS_API_KEY:
            return {"sent": False, "provider": "fast2sms", "reason": "FAST2SMS_API_KEY not configured"}
        local_number = to_phone[3:] if to_phone.startswith("+91") and len(to_phone) == 13 else to_phone.lstrip("+")
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    "https://www.fast2sms.com/dev/bulkV2",
                    headers={
                        "authorization": settings.FAST2SMS_API_KEY,
                        "Content-Type": "application/json",
                    },
                    json={
                        "route": "otp",
                        "variables_values": otp_code,
                        "numbers": local_number,
                    },
                )
            if resp.status_code == 200 and resp.json().get("return") is True:
                return {"sent": True, "provider": "fast2sms"}
            err = f"Fast2SMS HTTP {resp.status_code}: {resp.text[:200]}"
            logger.warning("Fast2SMS failed: %s", err)
            return {"sent": False, "provider": "fast2sms", "reason": err}
        except Exception as exc:  # noqa: BLE001
            logger.warning("Fast2SMS exception: %s", exc)
            return {"sent": False, "provider": "fast2sms", "reason": f"Fast2SMS error: {exc}"}

    if provider == "msg91":
        if not settings.MSG91_AUTH_KEY:
            return {"sent": False, "provider": "msg91", "reason": "MSG91_AUTH_KEY not configured"}
        mobile = to_phone.lstrip("+")
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    "https://control.msg91.com/api/v5/otp",
                    headers={"authkey": settings.MSG91_AUTH_KEY, "Content-Type": "application/json"},
                    json={
                        "template_id": settings.MSG91_TEMPLATE_ID,
                        "mobile": mobile,
                        "otp": otp_code,
                    },
                )
            if 200 <= resp.status_code < 300:
                return {"sent": True, "provider": "msg91"}
            err = f"MSG91 HTTP {resp.status_code}: {resp.text[:200]}"
            logger.warning("MSG91 failed: %s", err)
            return {"sent": False, "provider": "msg91", "reason": err}
        except Exception as exc:  # noqa: BLE001
            logger.warning("MSG91 exception: %s", exc)
            return {"sent": False, "provider": "msg91", "reason": f"MSG91 error: {exc}"}

    if provider == "webhook":
        if not settings.SMS_WEBHOOK_URL:
            return {"sent": False, "provider": "webhook", "reason": "SMS_WEBHOOK_URL not configured"}
        headers = {"Content-Type": "application/json"}
        if settings.SMS_WEBHOOK_TOKEN:
            headers["Authorization"] = f"Bearer {settings.SMS_WEBHOOK_TOKEN}"
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    settings.SMS_WEBHOOK_URL,
                    headers=headers,
                    json={
                        "phone_number": to_phone,
                        "otp_code": otp_code,
                        "message": message_text,
                    },
                )
            if 200 <= resp.status_code < 300:
                return {"sent": True, "provider": "webhook"}
            err = f"SMS webhook HTTP {resp.status_code}: {resp.text[:200]}"
            logger.warning("SMS webhook failed: %s", err)
            return {"sent": False, "provider": "webhook", "reason": err}
        except Exception as exc:  # noqa: BLE001
            logger.warning("SMS webhook exception: %s", exc)
            return {"sent": False, "provider": "webhook", "reason": f"SMS webhook error: {exc}"}

    logger.info("SMS delivery skipped (no SMS provider configured). To=%s", to_phone)
    return {
        "sent": False,
        "provider": "none",
        "reason": "Configure TWILIO_ACCOUNT_SID/TWILIO_AUTH_TOKEN/TWILIO_FROM_NUMBER, FAST2SMS_API_KEY, MSG91_AUTH_KEY, or SMS_WEBHOOK_URL",
    }

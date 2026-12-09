from html import escape


def _base_layout(*, badge: str, title: str, subtitle: str, body_html: str, footer_note: str) -> str:
    """Wrap email content in a responsive JAN NIDHI branded HTML shell."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(title)}</title>
</head>
<body style="margin:0;padding:0;background-color:#f1f5f9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#0f172a;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color:#f1f5f9;padding:28px 14px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:580px;background-color:#ffffff;border-radius:16px;overflow:hidden;border:1px solid #e2e8f0;box-shadow:0 8px 24px rgba(15,41,66,0.08);">
          <!-- Top Tricolor Accent -->
          <tr>
            <td style="height:4px;background:linear-gradient(90deg,#ea580c 0%,#ffffff 50%,#15803d 100%);font-size:0;line-height:0;">&nbsp;</td>
          </tr>
          <!-- Header -->
          <tr>
            <td style="background-color:#091b2c;padding:22px 28px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0">
                <tr>
                  <td>
                    <span style="display:inline-block;background-color:#163b5c;color:#ffffff;font-weight:800;font-size:14px;padding:7px 11px;border-radius:8px;letter-spacing:0.5px;vertical-align:middle;">JN</span>
                    <span style="display:inline-block;margin-left:10px;vertical-align:middle;">
                      <span style="display:block;color:#ffffff;font-size:16px;font-weight:700;letter-spacing:0.3px;">JAN NIDHI</span>
                      <span style="display:block;color:#fbbf24;font-size:11px;font-weight:600;">Every Rupee Accounted For. Every Project Visible.</span>
                    </span>
                  </td>
                  <td align="right" style="vertical-align:middle;">
                    <span style="display:inline-block;background-color:#0f2942;border:1px solid #1e4e79;color:#cbd5e1;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:0.8px;padding:4px 10px;border-radius:999px;">{escape(badge)}</span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>
          <!-- Title Block -->
          <tr>
            <td style="padding:28px 28px 10px 28px;">
              <h1 style="margin:0 0 8px 0;font-size:21px;line-height:1.3;font-weight:700;color:#091b2c;">{escape(title)}</h1>
              <p style="margin:0;font-size:14px;line-height:1.6;color:#475569;">{escape(subtitle)}</p>
            </td>
          </tr>
          <!-- Body -->
          <tr>
            <td style="padding:14px 28px 26px 28px;">
              {body_html}
            </td>
          </tr>
          <!-- Footer -->
          <tr>
            <td style="background-color:#f8fafc;border-top:1px solid #e2e8f0;padding:18px 28px;">
              <p style="margin:0 0 6px 0;font-size:12px;line-height:1.5;color:#64748b;">{escape(footer_note)}</p>
              <p style="margin:0;font-size:11px;color:#94a3b8;">JAN NIDHI — Independent National Public Transparency &amp; Fund Accountability Platform (All India)</p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def render_otp_email(*, code: str, purpose: str, expiry_minutes: int, cooldown_seconds: int) -> tuple[str, str]:
    """Return (plain_text, html) for a JAN NIDHI OTP verification email."""
    purpose_label = (
        "Account Registration"
        if purpose == "signup"
        else "Password Reset"
        if purpose == "reset"
        else "Secure Sign-In"
    )
    plain_text = (
        f"JAN NIDHI — {purpose_label} Verification Code\n\n"
        f"Your 6-digit One-Time Passcode (OTP) is: {code}\n\n"
        f"Valid for {expiry_minutes} minutes. You can request a new code after {cooldown_seconds} seconds.\n"
        "If you did not request this code, please ignore this email and never share your OTP with anyone."
    )
    body_html = f"""
      <div style="background-color:#f0f4f8;border:1px solid #d9e2ec;border-radius:12px;padding:20px;text-align:center;margin:8px 0 18px 0;">
        <div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1.2px;color:#1e4e79;margin-bottom:8px;">One-Time Passcode (OTP)</div>
        <div style="font-size:34px;font-weight:800;letter-spacing:8px;color:#091b2c;font-family:'Courier New',Courier,monospace;">{escape(code)}</div>
      </div>
      <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="border-collapse:collapse;">
        <tr>
          <td style="padding:10px 12px;background-color:#fff7ed;border-left:4px solid #ea580c;border-radius:6px;font-size:13px;line-height:1.5;color:#7c2d12;">
            <strong>Security Notice:</strong> This OTP expires in <strong>{expiry_minutes} minutes</strong>. Never share this code with anyone, including JAN NIDHI staff.
          </td>
        </tr>
      </table>
    """
    html = _base_layout(
        badge=purpose_label,
        title="Verify Your Email Address",
        subtitle="Use the 6-digit One-Time Passcode below to complete your verification on JAN NIDHI.",
        body_html=body_html,
        footer_note=f"Need a new code? You can request another OTP after {cooldown_seconds} seconds.",
    )
    return plain_text, html


def render_feedback_confirmation_email(
    *,
    citizen_name: str,
    subject: str,
    category: str,
    feedback_id: str,
) -> tuple[str, str]:
    """Return (plain_text, html) confirming citizen feedback / grievance receipt."""
    safe_name = citizen_name.strip() or "Citizen"
    plain_text = (
        f"Namaste {safe_name},\n\n"
        f"Thank you for submitting your feedback to JAN NIDHI.\n"
        f"Reference ID: {feedback_id}\n"
        f"Category: {category}\n"
        f"Subject: {subject}\n"
        f"Status: Submitted\n\n"
        "Our transparency review team logs every citizen report for public accountability."
    )
    body_html = f"""
      <p style="margin:0 0 14px 0;font-size:14px;line-height:1.6;color:#334155;">
        Namaste <strong>{escape(safe_name)}</strong>, your submission has been recorded on the JAN NIDHI Citizen Accountability Desk.
      </p>
      <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:14px;font-size:13px;color:#1e293b;">
        <tr>
          <td style="padding:6px 10px;color:#64748b;width:130px;">Reference ID</td>
          <td style="padding:6px 10px;font-weight:700;font-family:monospace;">{escape(feedback_id)}</td>
        </tr>
        <tr>
          <td style="padding:6px 10px;color:#64748b;">Category</td>
          <td style="padding:6px 10px;font-weight:600;text-transform:capitalize;">{escape(category)}</td>
        </tr>
        <tr>
          <td style="padding:6px 10px;color:#64748b;">Subject</td>
          <td style="padding:6px 10px;font-weight:600;">{escape(subject)}</td>
        </tr>
        <tr>
          <td style="padding:6px 10px;color:#64748b;">Current Status</td>
          <td style="padding:6px 10px;"><span style="display:inline-block;background-color:#dcfce7;color:#166534;font-weight:700;font-size:11px;padding:2px 8px;border-radius:999px;">Submitted</span></td>
        </tr>
      </table>
    """
    html = _base_layout(
        badge="Citizen Desk",
        title="Feedback & Grievance Received",
        subtitle="Your report is logged for public transparency and administrative review.",
        body_html=body_html,
        footer_note="You can track public feedback status anytime on the JAN NIDHI Citizen Feedback page.",
    )
    return plain_text, html


def render_notification_email(
    *,
    badge: str,
    title: str,
    subtitle: str,
    message: str,
    details: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Return (plain_text, html) for general important platform notifications."""
    details_lines = "\n".join(f"{k}: {v}" for k, v in (details or {}).items())
    plain_text = f"{title}\n\n{subtitle}\n\n{message}"
    if details_lines:
        plain_text += f"\n\n{details_lines}"

    rows_html = ""
    if details:
        rows = "".join(
            f'<tr><td style="padding:6px 10px;color:#64748b;width:140px;">{escape(k)}</td>'
            f'<td style="padding:6px 10px;font-weight:600;color:#0f172a;">{escape(v)}</td></tr>'
            for k, v in details.items()
        )
        rows_html = (
            '<table role="presentation" width="100%" cellspacing="0" cellpadding="0" '
            'style="margin-top:14px;background-color:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:10px;font-size:13px;">'
            f"{rows}</table>"
        )

    body_html = f"""
      <p style="margin:0;font-size:14px;line-height:1.65;color:#334155;">{escape(message)}</p>
      {rows_html}
    """
    html = _base_layout(
        badge=badge,
        title=title,
        subtitle=subtitle,
        body_html=body_html,
        footer_note="This is an automated security & accountability notification from JAN NIDHI.",
    )
    return plain_text, html

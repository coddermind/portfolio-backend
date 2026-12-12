"""Contact form email notifications via the Resend API.

Two emails go out for every genuine submission:
1. A notification to the site owner with the full submission details.
2. A confirmation to the person who submitted, from contact@muhammadabrar.com.

Sending is best effort. The message is always saved to the database first,
and any email failure is logged instead of breaking the form submission.
When RESEND_API_KEY is not configured, sending is skipped with a log line.
"""

import html
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings

logger = logging.getLogger(__name__)

RESEND_API_URL = "https://api.resend.com/emails"


def _send_email(*, to, subject, text, html_body, reply_to=None):
    api_key = getattr(settings, "RESEND_API_KEY", "")
    if not api_key:
        logger.warning("RESEND_API_KEY is not set, skipping contact email to %s", to)
        return False

    payload = {
        "from": settings.CONTACT_FROM_EMAIL,
        "to": [to],
        "subject": subject,
        "text": text,
        "html": html_body,
    }
    if reply_to:
        payload["reply_to"] = reply_to

    request = urllib.request.Request(
        RESEND_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "muhammadabrar.com contact form (Django)",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        logger.error("Resend rejected contact email to %s: %s %s", to, exc.code, body)
    except Exception:
        logger.exception("Failed to send contact email to %s", to)
    return False


def _wrap_html(title, body_html):
    return (
        '<div style="font-family:Arial,Helvetica,sans-serif;max-width:600px;'
        'margin:0 auto;padding:24px;color:#1a1a2e;line-height:1.6">'
        f'<h2 style="margin:0 0 16px;font-size:20px">{html.escape(title)}</h2>'
        f"{body_html}"
        '<hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0">'
        '<p style="font-size:13px;color:#6b7280;margin:0">'
        "Muhammad Abrar, muhammadabrar.com</p></div>"
    )


def send_contact_emails(contact_message):
    """Send owner notification and submitter confirmation. Never raises."""
    name = contact_message.name
    email = contact_message.email
    subject = contact_message.subject or "Website enquiry"
    message = contact_message.message
    from zoneinfo import ZoneInfo

    received = contact_message.created_at.astimezone(
        ZoneInfo("Asia/Karachi")
    ).strftime("%d %b %Y, %I:%M %p PKT")

    owner_text = (
        "New message from the muhammadabrar.com contact form.\n\n"
        f"Name: {name}\n"
        f"Email: {email}\n"
        f"Interested in: {subject}\n"
        f"Received: {received}\n\n"
        f"Message:\n{message}\n\n"
        "Reply to this email and it goes straight to them."
    )
    owner_html = _wrap_html(
        "New website enquiry",
        f"<p><strong>Name:</strong> {html.escape(name)}<br>"
        f"<strong>Email:</strong> {html.escape(email)}<br>"
        f"<strong>Interested in:</strong> {html.escape(subject)}<br>"
        f"<strong>Received:</strong> {html.escape(received)}</p>"
        f"<p>{html.escape(message).replace(chr(10), '<br>')}</p>"
        "<p>Reply to this email and it goes straight to them.</p>",
    )
    _send_email(
        to=settings.CONTACT_NOTIFY_EMAIL,
        subject=f"New enquiry: {name} ({subject})",
        text=owner_text,
        html_body=owner_html,
        reply_to=email,
    )

    first_name = name.split()[0] if name.split() else "there"
    confirm_text = (
        f"Hi {first_name},\n\n"
        "Thanks for getting in touch. Your message has reached me and I will "
        "reply myself, usually within one working day.\n\n"
        "Here is a copy of what you sent:\n\n"
        f"Interested in: {subject}\n"
        f"{message}\n\n"
        "If anything else comes to mind in the meantime, just reply to this email.\n\n"
        "Muhammad Abrar\nmuhammadabrar.com"
    )
    confirm_html = _wrap_html(
        "Thanks, your message is with me",
        f"<p>Hi {html.escape(first_name)},</p>"
        "<p>Thanks for getting in touch. Your message has reached me and I "
        "will reply myself, usually within one working day.</p>"
        "<p><strong>Here is a copy of what you sent:</strong></p>"
        f"<p><strong>Interested in:</strong> {html.escape(subject)}<br>"
        f"{html.escape(message).replace(chr(10), '<br>')}</p>"
        "<p>If anything else comes to mind in the meantime, just reply to "
        "this email.</p>",
    )
    _send_email(
        to=email,
        subject="Thanks for your message, I will reply within one working day",
        text=confirm_text,
        html_body=confirm_html,
        reply_to="contact@muhammadabrar.com",
    )

"""Verified WAHA webhook processing for WhatsApp leads.

WAHA signs the raw JSON body with HMAC-SHA512 when hmac.key is set on the
session webhook. Incoming replies are matched by normalized phone, stored,
and turned into a pending reply draft. Replies are never auto-sent.
"""

import hashlib
import hmac
import threading

from django.db import IntegrityError, close_old_connections, transaction
from django.utils import timezone

from core.contact_email import send_lead_reply_notification
from core.lead_ai import generate_ai_message
from core.lead_messaging import detect_objection, suggest_status
from core.models import Lead, LeadReplyDraft, LeadSendLog, LeadSettings, LeadWebhookEvent, normalize_phone


def verify_waha_signature(raw_body: bytes, signature: str, secret: str, algorithm: str = "sha512") -> bool:
    if not secret or not signature or (algorithm or "sha512").lower() != "sha512":
        return False
    expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha512).hexdigest()
    return hmac.compare_digest(expected, signature.strip().lower())


def _walk_values(value, keys):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in keys and isinstance(item, (str, int)):
                yield str(item)
            yield from _walk_values(item, keys)
    elif isinstance(value, list):
        for item in value:
            yield from _walk_values(item, keys)


def extract_phone(payload: dict) -> str:
    candidates = list(_walk_values(payload, {
        "from", "chatId", "chat_id", "participant", "author", "remoteJid",
        "sender", "contactId", "phoneNumber", "phone", "to",
    }))
    for candidate in candidates:
        value = candidate.strip()
        if "@g.us" in value or "@lid" in value or "status@broadcast" in value:
            continue
        digits = normalize_phone(value.split("@")[0])
        if 7 <= len(digits) <= 15:
            return digits
    return ""


def extract_body(payload: dict) -> str:
    for key in ("body", "text", "message", "caption"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    media = payload.get("media")
    if isinstance(media, dict) and media.get("caption"):
        return str(media["caption"]).strip()
    message_type = str(payload.get("type") or "").strip()
    if message_type and message_type not in {"chat", "text"}:
        return f"[{message_type} message received on WhatsApp]"
    return ""


def extract_message_id(payload: dict) -> str:
    value = payload.get("id")
    if isinstance(value, dict):
        return str(value.get("_serialized") or value.get("id") or "")[:300]
    return str(value or payload.get("messageId") or "")[:300]


def _notify_owner(lead_id: int, incoming: str) -> None:
    close_old_connections()
    try:
        lead = Lead.objects.get(pk=lead_id)
        send_lead_reply_notification(lead, incoming)
    except Exception:
        pass
    finally:
        close_old_connections()


def process_waha_event(data: dict) -> dict:
    event_type = str(data.get("event") or "unknown")[:80]
    session = str(data.get("session") or "")[:120]
    payload = data.get("payload") if isinstance(data.get("payload"), dict) else {}
    event_id = str(data.get("id") or "")[:160]
    phone = extract_phone(payload)
    body = extract_body(payload) if event_type == "message" else ""
    ack = str(payload.get("ackName") or payload.get("ack") or "")[:40] if event_type == "message.ack" else ""
    message_id = extract_message_id(payload)

    with transaction.atomic():
        if event_id and LeadWebhookEvent.objects.filter(event_id=event_id).exists():
            return {"ok": True, "duplicate": True, "event": event_type}
        lead = None
        if phone:
            lead = (
                Lead.objects.filter(phone_normalized=phone)
                .order_by("-updated_at", "-id")
                .first()
            )
        detail = "Stored."
        draft_id = None
        notify = False
        if event_type == "message":
            if payload.get("fromMe") or payload.get("from_me"):
                detail = "Outgoing message ignored."
                lead = lead
            elif lead:
                suggested = suggest_status(body) if body else Lead.Status.REPLIED
                if lead.status not in {Lead.Status.WON, Lead.Status.LOST, Lead.Status.OPTED_OUT}:
                    lead.status = suggested
                elif suggested == Lead.Status.OPTED_OUT:
                    lead.status = Lead.Status.OPTED_OUT
                lead.last_reply_at = timezone.now()
                lead.last_reply_message = body
                lead.last_error = ""
                lead.save(update_fields=["status", "last_reply_at", "last_reply_message", "last_error", "updated_at"])
                detail = f"Reply matched to lead. Status is now {lead.status}. Follow-ups stopped."
                notify = bool(body)
                if body:
                    kind = detect_objection(body)
                    ai_message = generate_ai_message(lead, "reply", incoming=body)
                    draft = LeadReplyDraft.objects.create(
                        lead=lead, kind=kind, incoming_message=body,
                        draft_text=ai_message.output,
                        language=lead.language or ("Roman Urdu" if (lead.country or "").lower() == "pakistan" else "English"),
                        suggested_status=suggested,
                    )
                    draft_id = draft.id
                LeadSendLog.objects.create(
                    lead=lead, user=None, channel="waha_webhook",
                    result=LeadSendLog.Result.SKIPPED,
                    detail=detail + (f" Draft #{draft_id} pending approval." if draft_id else ""),
                    message_preview=body[:500],
                )
            else:
                detail = "Incoming message stored. No lead matched this phone number."
        elif event_type == "message.ack":
            detail = f"Delivery acknowledgement stored: {ack or 'unknown'}."
        elif event_type == "session.status":
            detail = f"Session status: {payload.get('status') or 'unknown'}."
        try:
            event = LeadWebhookEvent.objects.create(
                event_id=event_id, event_type=event_type, session=session,
                lead=lead, phone_normalized=phone, message_id=message_id,
                body=body, ack=ack, payload=data, detail=detail,
            )
        except IntegrityError:
            return {"ok": True, "duplicate": True, "event": event_type}
        settings_obj = LeadSettings.load()
        settings_obj.webhook_last_event_at = timezone.now()
        settings_obj.webhook_last_event_type = event_type
        settings_obj.webhook_last_error = ""
        settings_obj.webhook_last_rejected_at = None
        settings_obj.webhook_last_rejected_reason = ""
        settings_obj.save(update_fields=[
            "webhook_last_event_at", "webhook_last_event_type", "webhook_last_error",
            "webhook_last_rejected_at", "webhook_last_rejected_reason", "updated_at",
        ])
    if notify and lead:
        threading.Thread(target=_notify_owner, args=(lead.id, body), daemon=True).start()
    return {
        "ok": True, "duplicate": False, "event": event_type,
        "lead_id": lead.id if lead else None, "draft_id": draft_id,
        "detail": detail, "webhook_event_id": event.id,
    }

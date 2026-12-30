"""Verified WAHA webhook processing for WhatsApp leads.

WAHA signs the raw JSON body with HMAC-SHA512 when hmac.key is set on the
session webhook. Incoming replies are matched by normalized phone, stored,
and turned into a pending reply draft. Replies are never auto-sent.
"""

import hashlib
import hmac
import threading
from datetime import timedelta

from django.db import IntegrityError, close_old_connections, transaction
from django.utils import timezone

from core.contact_email import send_lead_reply_notification
from core.lead_ai import generate_ai_message
from core.lead_messaging import detect_objection, suggest_status
from core.models import Lead, LeadReplyDraft, LeadSendLog, LeadSettings, LeadWebhookEvent, normalize_phone
from core.waha import waha_resolve_lid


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


# NOWEB direct chats often arrive from a hidden @lid identifier. The real
# phone JID then sits in an *Alt / *Pn companion field inside _data.key.
_ALT_PHONE_KEYS = {
    "remoteJidAlt", "participantAlt", "senderPn", "participantPn",
    "remoteJidPn", "phoneNumber", "phone",
}
_SENDER_KEYS = {
    "from", "chatId", "chat_id", "participant", "author", "remoteJid",
    "sender", "contactId",
}


def _phone_from_candidates(candidates) -> str:
    for candidate in candidates:
        value = str(candidate).strip()
        if "@g.us" in value or "@lid" in value or "@newsletter" in value or "status@broadcast" in value:
            continue
        digits = normalize_phone(value.split("@")[0])
        if 7 <= len(digits) <= 15:
            return digits
    return ""


def extract_phone(payload: dict) -> str:
    # Companion phone fields first: when from/chatId is @lid, these carry
    # the real number. Never use "to": on an incoming message that is our
    # own number, which previously masked the real sender.
    phone = _phone_from_candidates(_walk_values(payload, _ALT_PHONE_KEYS))
    if phone:
        return phone
    return _phone_from_candidates(_walk_values(payload, _SENDER_KEYS))


def extract_lid(payload: dict) -> str:
    for candidate in _walk_values(payload, _SENDER_KEYS):
        value = str(candidate).strip()
        if value.endswith("@lid"):
            return value
    return ""


def resolve_sender_phone(payload: dict) -> str:
    phone = extract_phone(payload)
    if phone:
        return phone
    lid = extract_lid(payload)
    return waha_resolve_lid(lid) if lid else ""


def _payload_timestamp(payload: dict):
    raw = payload.get("timestamp") or payload.get("messageTimestamp")
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None
    if value > 10_000_000_000:
        value //= 1000
    from datetime import datetime, timezone as dt_timezone

    try:
        return datetime.fromtimestamp(value, tz=dt_timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None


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
    phone = resolve_sender_phone(payload) if event_type == "message" else extract_phone(payload)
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
        processed = True
        message_at = _payload_timestamp(payload)
        if event_type == "message":
            if payload.get("fromMe") or payload.get("from_me"):
                detail = "Outgoing message ignored."
                lead = lead
            elif lead and message_at and lead.system_sent_at and message_at < lead.system_sent_at - timedelta(minutes=5):
                # Session restart/history sync replays old chats. Store for
                # audit, but never treat them as a fresh lead reply.
                processed = False
                detail = "Historical message from before this lead was messaged. Stored only."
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
                body=body, ack=ack, payload=data, detail=detail, processed=processed,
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


def rematch_unmatched_replies(limit: int = 200) -> int:
    """Backfill replies stored unmatched before LID phone extraction.

    Only system-messaged leads, only messages at/after we messaged them,
    so history-sync replays and other chats stay out of the inbox.
    Returns how many events were matched.
    """
    since = timezone.now() - timedelta(days=14)
    events = (
        LeadWebhookEvent.objects.filter(
            event_type="message", lead__isnull=True, created_at__gte=since
        )
        .exclude(body="")
        .order_by("-created_at", "-id")[:limit]
    )
    matched = 0
    for event in events:
        data = event.payload if isinstance(event.payload, dict) else {}
        payload = data.get("payload") if isinstance(data.get("payload"), dict) else data
        if payload.get("fromMe") or payload.get("from_me"):
            continue
        phone = resolve_sender_phone(payload) or event.phone_normalized
        if not phone:
            continue
        lead = (
            Lead.objects.filter(phone_normalized=phone, system_sent_at__isnull=False)
            .order_by("-system_sent_at", "-id")
            .first()
        )
        if not lead:
            continue
        message_at = _payload_timestamp(payload) or event.created_at
        if message_at < lead.system_sent_at - timedelta(minutes=5):
            continue
        with transaction.atomic():
            suggested = suggest_status(event.body)
            if lead.status not in {Lead.Status.WON, Lead.Status.LOST, Lead.Status.OPTED_OUT}:
                lead.status = suggested
            elif suggested == Lead.Status.OPTED_OUT:
                lead.status = Lead.Status.OPTED_OUT
            if not lead.last_reply_at or message_at >= lead.last_reply_at:
                lead.last_reply_at = message_at
                lead.last_reply_message = event.body
            lead.last_error = ""
            lead.save(update_fields=["status", "last_reply_at", "last_reply_message", "last_error", "updated_at"])
            event.lead = lead
            event.phone_normalized = phone
            event.processed = True
            event.detail = f"Reply matched to lead on recheck. Status is now {lead.status}. Follow-ups stopped."
            event.save(update_fields=["lead", "phone_normalized", "processed", "detail"])
            if not LeadReplyDraft.objects.filter(lead=lead, incoming_message=event.body).exists():
                ai_message = generate_ai_message(lead, "reply", incoming=event.body)
                LeadReplyDraft.objects.create(
                    lead=lead, kind=detect_objection(event.body),
                    incoming_message=event.body, draft_text=ai_message.output,
                    language=lead.language or ("Roman Urdu" if (lead.country or "").lower() == "pakistan" else "English"),
                    suggested_status=suggested,
                )
        matched += 1
    return matched

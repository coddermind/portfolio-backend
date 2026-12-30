"""Admin API for WhatsApp client-hunting leads.

Everything here is superuser-only. Sending goes through WAHA (unofficial
WhatsApp Web gateway) via core.waha; nothing is ever sent automatically
on import. Bulk sends run in a background thread with human delays, a
daily limit, and a pause/stop flag checked between sends.
"""

import csv
import hashlib
import hmac
import io
import json
import random
import threading
import time
from datetime import date, datetime, timedelta
from datetime import time as dt_time
from zoneinfo import ZoneInfo
from decimal import Decimal, InvalidOperation

from django.db import IntegrityError, close_old_connections
from django.db.models import Count, Q
from django.db.models.functions import Coalesce
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from core.lead_ai import ai_summary, generate_ai_message
from core.lead_messaging import (
    default_followup_sequence,
    detect_objection,
    fill_default_followups,
    generate_reply_draft,
    suggest_status,
)
from core.models import (
    Lead,
    LeadAIMessage,
    LeadImportBatch,
    LeadBulkSendJob,
    LeadReplyDraft,
    LeadSendLog,
    LeadSettings,
    LeadWebhookEvent,
    normalize_phone,
)
from core.permissions import IsSuperUser
from core.waha import WEBHOOK_EVENTS, WahaError, configure_waha_webhook, waha_config, waha_configured, waha_send_text, waha_session_action, waha_status, webhook_public_url, webhook_summary
from core.waha_webhook import process_waha_event, rematch_unmatched_replies, verify_waha_signature
from core.whatsapp_media import extract_message_content

LEAD_FIELDS = [
    "business_name", "country", "city", "niche", "website", "phone_whatsapp",
    "email", "problem", "service_angle", "first_message", "priority",
    "source_url", "status", "notes", "campaign",
    "pay_potential_reason", "language",
    "followup_day2_message", "followup_day5_message", "followup_day10_message",
]
FOLLOWUP_OFFSETS_DAYS = [2, 5, 10]
FOLLOWUP_FIELDS = [
    "followup_day2_message", "followup_day5_message", "followup_day10_message",
]
# Follow-ups stop as soon as the lead engages or closes.
FOLLOWUP_ACTIVE_STATUSES = {Lead.Status.SENT, Lead.Status.FAILED}
EXPORT_FIELDS = [
    "id", "business_name", "country", "city", "niche", "website",
    "phone_whatsapp", "email", "rating", "reviews", "problem",
    "service_angle", "first_message", "priority", "source_url", "status",
    "notes", "campaign", "service_needed", "service_tags", "pay_potential",
    "pay_potential_reason", "language", "preferred_channel",
    "followup_day2_message", "followup_day5_message", "followup_day10_message",
    "followup_step", "sent_at", "last_error", "imported_at", "import_batch_id",
    "import_batch_filename", "imported_at_is_estimated", "created_at", "updated_at",
]
# Header aliases accepted on import (normalized: lower, spaces/dashes -> _).
HEADER_ALIASES = {
    "business_name": "business_name", "business": "business_name", "name": "business_name",
    "company": "business_name", "company_name": "business_name",
    "country": "country", "city": "city", "niche": "niche", "category": "niche",
    "website": "website", "site": "website", "url": "website",
    "phone_whatsapp": "phone_whatsapp", "phone": "phone_whatsapp",
    "whatsapp": "phone_whatsapp", "whatsapp_number": "phone_whatsapp",
    "number": "phone_whatsapp", "mobile": "phone_whatsapp", "contact_number": "phone_whatsapp",
    "email": "email", "rating": "rating", "reviews": "reviews",
    "review_count": "reviews", "problem": "problem", "issue": "problem",
    "service_angle": "service_angle", "angle": "service_angle", "pitch": "service_angle",
    "first_message": "first_message", "message": "first_message",
    "whatsapp_message": "first_message", "priority": "priority",
    "source_url": "source_url", "source": "source_url",
    "status": "status", "notes": "notes", "note": "notes",
    "campaign": "campaign", "batch": "campaign",
    "service_needed": "service_needed", "service": "service_needed",
    "service_category": "service_needed", "category_needed": "service_needed",
    "service_tags": "service_tags", "tags": "service_tags",
    "pay_potential": "pay_potential", "paying_potential": "pay_potential",
    "pay_potential_reason": "pay_potential_reason",
    "language": "language", "preferred_channel": "preferred_channel",
    "channel": "preferred_channel",
    "followup_day2_message": "followup_day2_message", "followup_1": "followup_day2_message",
    "followup_day5_message": "followup_day5_message", "followup_2": "followup_day5_message",
    "followup_day10_message": "followup_day10_message", "followup_3": "followup_day10_message",
}
SENDABLE_STATUSES = {Lead.Status.NEW, Lead.Status.QUEUED, Lead.Status.FAILED}


def serialize_lead(lead: Lead) -> dict:
    return {
        "id": lead.id,
        "business_name": lead.business_name,
        "country": lead.country,
        "city": lead.city,
        "niche": lead.niche,
        "website": lead.website,
        "phone_whatsapp": lead.phone_whatsapp,
        "email": lead.email,
        "rating": str(lead.rating) if lead.rating is not None else None,
        "reviews": lead.reviews,
        "problem": lead.problem,
        "service_angle": lead.service_angle,
        "first_message": lead.first_message,
        "priority": lead.priority,
        "source_url": lead.source_url,
        "status": lead.status,
        "notes": lead.notes,
        "campaign": lead.campaign,
        "service_needed": lead.service_needed,
        "service_tags": lead.service_tags or [],
        "pay_potential": lead.pay_potential,
        "pay_potential_reason": lead.pay_potential_reason,
        "language": lead.language,
        "preferred_channel": lead.preferred_channel,
        "followup_day2_message": lead.followup_day2_message,
        "followup_day5_message": lead.followup_day5_message,
        "followup_day10_message": lead.followup_day10_message,
        "followup_step": lead.followup_step,
        **_followup_state(lead),
        "sent_at": lead.sent_at.isoformat() if lead.sent_at else None,
        "last_reply_at": lead.last_reply_at.isoformat() if lead.last_reply_at else None,
        "last_reply_message": lead.last_reply_message,
        "system_sent_at": lead.system_sent_at.isoformat() if lead.system_sent_at else None,
        "last_outbound_message": lead.last_outbound_message,
        "last_error": lead.last_error,
        "import_batch_id": lead.import_batch_id,
        "import_batch_filename": lead.import_batch.filename if lead.import_batch_id else "",
        "import_batch": (
            {
                "id": lead.import_batch.id,
                "filename": lead.import_batch.filename,
                "campaign": lead.import_batch.campaign,
                "imported_at": lead.import_batch.imported_at.isoformat(),
                "created_count": lead.import_batch.created_count,
            }
            if lead.import_batch_id else None
        ),
        "imported_at": lead.imported_at.isoformat() if lead.imported_at else None,
        "imported_at_is_estimated": lead.imported_at_is_estimated,
        "effective_import_date": (lead.imported_at or lead.created_at).isoformat() if (lead.imported_at or lead.created_at) else None,
        "created_at": lead.created_at.isoformat() if lead.created_at else None,
        "updated_at": lead.updated_at.isoformat() if lead.updated_at else None,
    }


def _clean_priority(value) -> str:
    value = str(value or "").strip().lower()
    if value in {"a", "high", "1"}:
        return Lead.Priority.HIGH
    if value in {"c", "low", "3"}:
        return Lead.Priority.LOW
    return Lead.Priority.MEDIUM


def _clean_status(value, default=Lead.Status.NEW) -> str:
    value = str(value or "").strip().lower().replace(" ", "_").replace("-", "_")
    valid = {choice.value for choice in Lead.Status}
    return value if value in valid else default


SERVICE_ALIASES = {
    "whatsapp": "whatsapp_automation", "whatsapp_automation": "whatsapp_automation",
    "website": "website", "web": "website", "site": "website",
    "online_store": "online_store", "store": "online_store", "ecommerce": "online_store",
    "e_commerce": "online_store", "shopify": "online_store",
    "booking": "booking", "appointments": "booking", "reservation": "booking",
    "social_media": "social_media", "social": "social_media", "instagram": "social_media",
    "crm": "crm_follow_up", "crm_follow_up": "crm_follow_up", "follow_up": "crm_follow_up",
    "custom_software": "custom_software", "software": "custom_software", "app": "custom_software",
    "tax": "tax_accountancy", "accountancy": "tax_accountancy",
    "tax_accountancy": "tax_accountancy", "accounting": "tax_accountancy",
    "other": "other",
}


def _clean_service(value, default="whatsapp_automation") -> str:
    key = str(value or "").strip().lower().replace(" ", "_").replace("-", "_").replace("/", "_")
    key = key.replace("__", "_").strip("_")
    if key in SERVICE_ALIASES:
        return SERVICE_ALIASES[key]
    if not key:
        return default
    # Human labels like "tax/accountancy team" or "WhatsApp automation".
    for needle, service in [
        ("tax", "tax_accountancy"), ("accountan", "tax_accountancy"),
        ("whatsapp", "whatsapp_automation"), ("booking", "booking"),
        ("store", "online_store"), ("shop", "online_store"),
        ("social", "social_media"), ("crm", "crm_follow_up"),
        ("website", "website"), ("web", "website"),
        ("software", "custom_software"),
    ]:
        if needle in key:
            return service
    return "other"


def _clean_pay_potential(value, default="unknown") -> str:
    key = str(value or "").strip().lower()
    if key in {"high", "a", "1"}:
        return "high"
    if key in {"medium", "med", "b", "2"}:
        return "medium"
    if key in {"low", "c", "3"}:
        return "low"
    return default


def _clean_channel(value, default="whatsapp") -> str:
    key = str(value or "").strip().lower()
    return key if key in {"whatsapp", "email", "both"} else default


def _clean_tags(value) -> list:
    if isinstance(value, list):
        raw = value
    elif isinstance(value, str):
        raw = value.replace(";", ",").split(",")
    else:
        raw = []
    tags = []
    for item in raw:
        tag = _clean_service(item, default="")
        label = str(item or "").strip()
        value_out = tag if tag else label
        if value_out and value_out not in tags:
            tags.append(value_out)
    return tags[:10]


def _followup_state(lead: Lead) -> dict:
    """Next follow-up due date computed from sent_at (day 2/5/10)."""
    state = {
        "followup_due_at": None,
        "followup_due": False,
        "next_followup_message": "",
        "next_followup_day": None,
    }
    if (
        not lead.system_sent_at
        or lead.status not in FOLLOWUP_ACTIVE_STATUSES
        or lead.followup_step >= len(FOLLOWUP_OFFSETS_DAYS)
    ):
        return state
    offset = FOLLOWUP_OFFSETS_DAYS[lead.followup_step]
    due_at = lead.system_sent_at + timedelta(days=offset)
    state["followup_due_at"] = due_at.isoformat()
    state["followup_due"] = timezone.now() >= due_at
    state["next_followup_day"] = offset
    state["next_followup_message"] = getattr(lead, FOLLOWUP_FIELDS[lead.followup_step])
    return state


def _parse_rating(value):
    try:
        rating = Decimal(str(value).strip())
    except (InvalidOperation, AttributeError):
        return None
    return rating if Decimal("0") <= rating <= Decimal("5") else None


def _parse_reviews(value):
    try:
        return max(0, int(float(str(value).replace(",", "").strip())))
    except (TypeError, ValueError):
        return None


def _apply_lead_fields(lead: Lead, data) -> None:
    for key in LEAD_FIELDS:
        if key not in data:
            continue
        value = data.get(key)
        if key == "priority":
            lead.priority = _clean_priority(value)
        elif key == "status":
            lead.status = _clean_status(value, default=lead.status)
        else:
            setattr(lead, key, str(value or "").strip())
    if "service_needed" in data:
        lead.service_needed = _clean_service(data.get("service_needed"), default=lead.service_needed)
    if "service_tags" in data:
        lead.service_tags = _clean_tags(data.get("service_tags"))
    if "pay_potential" in data:
        lead.pay_potential = _clean_pay_potential(data.get("pay_potential"), default=lead.pay_potential)
    if "preferred_channel" in data:
        lead.preferred_channel = _clean_channel(data.get("preferred_channel"), default=lead.preferred_channel)
    if "followup_step" in data:
        try:
            lead.followup_step = max(0, min(3, int(data.get("followup_step"))))
        except (TypeError, ValueError):
            pass
    if "rating" in data:
        lead.rating = _parse_rating(data.get("rating"))
    if "reviews" in data:
        lead.reviews = _parse_reviews(data.get("reviews"))


def _duplicate_exists(business_name: str, phone: str, exclude_id=None) -> bool:
    digits = normalize_phone(phone)
    if not digits:
        return False
    normalized_name = " ".join(str(business_name or "").strip().lower().split())
    qs = Lead.objects.filter(phone_normalized=digits, business_normalized=normalized_name)
    if exclude_id:
        qs = qs.exclude(pk=exclude_id)
    return qs.exists()


def _parse_filter_date(value):
    try:
        return date.fromisoformat(str(value or "").strip())
    except ValueError:
        return None


def _filtered_leads(params):
    qs = Lead.objects.select_related("import_batch").annotate(
        _effective_import_date=Coalesce("imported_at", "created_at")
    )
    # Import-date range in Pakistan time (the admin user's timezone),
    # inclusive on both ends. Combines with every other filter and export.
    karachi = ZoneInfo("Asia/Karachi")
    imported_from = _parse_filter_date(params.get("imported_from"))
    imported_to = _parse_filter_date(params.get("imported_to"))
    if imported_from:
        qs = qs.filter(_effective_import_date__gte=datetime.combine(imported_from, dt_time.min, karachi))
    if imported_to:
        qs = qs.filter(_effective_import_date__lt=datetime.combine(imported_to + timedelta(days=1), dt_time.min, karachi))
    batch_value = str(params.get("import_batch") or "").strip()
    if batch_value.isdigit():
        qs = qs.filter(import_batch_id=int(batch_value))
    query = (params.get("q") or "").strip()
    if query:
        qs = qs.filter(
            Q(business_name__icontains=query)
            | Q(phone_whatsapp__icontains=query)
            | Q(email__icontains=query)
            | Q(city__icontains=query)
            | Q(niche__icontains=query)
            | Q(campaign__icontains=query)
            | Q(problem__icontains=query)
        )
    for param, field in [
        ("status", "status"), ("country", "country"),
        ("niche", "niche"), ("campaign", "campaign"), ("priority", "priority"),
        ("service_needed", "service_needed"), ("pay_potential", "pay_potential"),
        ("language", "language"), ("preferred_channel", "preferred_channel"),
    ]:
        value = (params.get(param) or "").strip()
        if value:
            qs = qs.filter(**{f"{field}__iexact": value})
    if str(params.get("followup_due") or "").lower() in {"1", "true", "yes"}:
        now = timezone.now()
        due_ids = [
            lead.id
            for lead in qs.filter(
                status__in=FOLLOWUP_ACTIVE_STATUSES, system_sent_at__isnull=False, followup_step__lt=3
            )
            if lead.system_sent_at + timedelta(days=FOLLOWUP_OFFSETS_DAYS[lead.followup_step]) <= now
        ]
        qs = qs.filter(pk__in=due_ids)
    return qs


def _lead_stats() -> dict:
    by_status = {
        row["status"]: row["count"]
        for row in Lead.objects.values("status").annotate(count=Count("id"))
    }
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    sent_today = LeadSendLog.objects.filter(
        result__in=[LeadSendLog.Result.SENT, LeadSendLog.Result.MANUAL_SENT],
        created_at__gte=today_start,
    ).count()
    settings_obj = LeadSettings.load()
    def breakdown(field, choices=None):
        counts = {
            (row[field] or ""): row["count"]
            for row in Lead.objects.values(field).annotate(count=Count("id"))
        }
        if choices:
            return {choice.value: counts.get(choice.value, 0) for choice in choices}
        return dict(sorted(counts.items(), key=lambda item: -item[1])[:15])

    return {
        "total": Lead.objects.count(),
        "by_status": {choice.value: by_status.get(choice.value, 0) for choice in Lead.Status},
        "by_service": breakdown("service_needed", Lead.ServiceNeeded),
        "by_country": breakdown("country"),
        "by_pay_potential": breakdown("pay_potential", Lead.PayPotential),
        "sent_today": sent_today,
        "daily_limit": settings_obj.daily_limit,
        "remaining_today": max(0, settings_obj.daily_limit - sent_today),
    }


def _incoming_reply_events():
    """Incoming WhatsApp message webhook events for the replies inbox.

    Only replies from leads messaged through this system are shown.
    Unmatched chats and leads never sent from here stay stored in the
    database for audit, but never appear in the inbox or unread count.
    Our own outgoing messages (payload fromMe) are also excluded.
    """
    # JSON key may be absent on older events; a plain exclude(fromMe=True)
    # would drop those rows too (NULL comparison), so allow missing keys.
    from django.db.models.fields.json import KeyTextTransform, KeyTransform

    return (
        LeadWebhookEvent.objects.filter(event_type="message", processed=True, lead__isnull=False, lead__system_sent_at__isnull=False)
        .annotate(
            _from_me=KeyTextTransform("fromMe", KeyTransform("payload", "payload")),
            _from_me_alt=KeyTextTransform("from_me", KeyTransform("payload", "payload")),
        )
        .filter(Q(_from_me__isnull=True) | ~Q(_from_me="true"))
        .filter(Q(_from_me_alt__isnull=True) | ~Q(_from_me_alt="true"))
        .order_by("-created_at", "-id")
    )


def _lead_alerts() -> dict:
    """In-admin alerts: follow-ups due, failed sends, replies, pending drafts."""
    # Backfill any reply stored unmatched (e.g. @lid sender before phone
    # extraction covered companion fields) so it reaches this inbox.
    try:
        rematch_unmatched_replies()
    except Exception:
        pass
    now = timezone.now()
    followups_due = []
    for lead in Lead.objects.filter(
        status__in=FOLLOWUP_ACTIVE_STATUSES, system_sent_at__isnull=False, followup_step__lt=3
    ).order_by("system_sent_at")[:200]:
        state = _followup_state(lead)
        if state["followup_due"]:
            followups_due.append(
                {
                    "lead_id": lead.id,
                    "business_name": lead.business_name,
                    "phone_whatsapp": lead.phone_whatsapp,
                    "followup_day": state["next_followup_day"],
                    "due_at": state["followup_due_at"],
                }
            )
    failed = [
        {
            "lead_id": lead.id,
            "business_name": lead.business_name,
            "last_error": lead.last_error[:200],
            "updated_at": lead.updated_at.isoformat(),
        }
        for lead in Lead.objects.filter(status=Lead.Status.FAILED).order_by("-updated_at")[:20]
    ]
    replies = [
        {
            "lead_id": lead.id,
            "business_name": lead.business_name,
            "status": lead.status,
            "last_reply_message": lead.last_reply_message,
            "last_reply_at": lead.last_reply_at.isoformat() if lead.last_reply_at else None,
            "updated_at": lead.updated_at.isoformat(),
        }
        for lead in Lead.objects.filter(
            status__in=[Lead.Status.REPLIED, Lead.Status.INTERESTED],
            system_sent_at__isnull=False,
        ).order_by("-updated_at")[:20]
    ]
    pending_drafts = LeadReplyDraft.objects.filter(
        status=LeadReplyDraft.DraftStatus.PENDING,
        lead__system_sent_at__isnull=False,
    ).count()
    inbox_qs = _incoming_reply_events()
    inbox_events = list(inbox_qs.select_related("lead")[:300])
    # Related pending reply draft per event: same lead, exact incoming text.
    draft_by_key = {}
    lead_ids = {event.lead_id for event in inbox_events if event.lead_id and event.body}
    if lead_ids:
        for draft in LeadReplyDraft.objects.filter(
            lead_id__in=lead_ids, status=LeadReplyDraft.DraftStatus.PENDING
        ).order_by("-created_at", "-id"):
            draft_by_key.setdefault((draft.lead_id, draft.incoming_message), draft.id)
    replies_inbox = [
        {
            "id": event.id,
            "lead_id": event.lead_id,
            "business_name": event.lead.business_name if event.lead_id else None,
            "phone": event.phone_normalized,
            "unmatched": event.lead_id is None,
            "body": event.body,
            "detail": event.detail,
            "created_at": event.created_at.isoformat(),
            "read_at": event.read_at.isoformat() if event.read_at else None,
            "is_read": event.read_at is not None,
            "unread": event.read_at is None,
            "pending_draft_id": draft_by_key.get((event.lead_id, event.body)) if event.lead_id else None,
            **{k:v for k,v in extract_message_content((event.payload or {}).get("payload") or {}).items() if k!="media_url"},
            "media_proxy_url": f"/api/admin/leads/replies/{event.id}/media" if extract_message_content((event.payload or {}).get("payload") or {}).get("media_url") else "",
        }
        for event in inbox_events
    ]
    replies_unread_count = inbox_qs.filter(read_at__isnull=True).count()
    # Group every reply from the same lead into one collapsible thread.
    thread_map = {}
    for item in replies_inbox:
        if not item["lead_id"]:
            continue
        thread_map.setdefault(item["lead_id"], []).append(item)
    draft_by_lead = {}
    if thread_map:
        for draft in LeadReplyDraft.objects.select_related("lead", "created_by", "reviewed_by").filter(
            lead_id__in=thread_map.keys(),
            status__in=[LeadReplyDraft.DraftStatus.PENDING, LeadReplyDraft.DraftStatus.APPROVED],
        ).order_by("-created_at", "-id"):
            draft_by_lead.setdefault(draft.lead_id, draft)
    outbound_by_lead = {}
    if thread_map:
        for log in LeadSendLog.objects.filter(
            lead_id__in=thread_map.keys(), result=LeadSendLog.Result.SENT,
        ).exclude(message_preview="").order_by("created_at", "id"):
            outbound_by_lead.setdefault(log.lead_id, []).append(log)
    replies_threads = []
    for lead_id, items in thread_map.items():
        chronological = sorted(items, key=lambda x: (x["created_at"], x["id"]))
        latest = chronological[-1]
        lead = next((event.lead for event in inbox_events if event.lead_id == lead_id), None)
        # The message this conversation is answering: latest system outbound
        # sent before the latest reply (first message or a follow-up).
        latest_at = latest["created_at"]
        candidates = [log for log in outbound_by_lead.get(lead_id, []) if log.created_at.isoformat() <= latest_at]
        log = candidates[-1] if candidates else None
        if log:
            detail_lower = (log.detail or "").lower()
            kind = "followup" if "follow" in detail_lower else "reply" if "reply draft" in detail_lower else "first_message"
            original = {
                "kind": kind,
                "label": "Follow-up message" if kind == "followup" else "Approved reply" if kind == "reply" else "First message",
                "body": log.message_preview,
                "sent_at": log.created_at.isoformat(),
                "status": log.result,
                "detail": log.detail,
            }
        elif lead and lead.first_message:
            original = {
                "kind": "first_message", "label": "First message",
                "body": lead.first_message,
                "sent_at": lead.system_sent_at.isoformat() if lead.system_sent_at else None,
                "status": "sent" if lead.system_sent_at else lead.status,
                "detail": "Stored first message sent through this system.",
            }
        else:
            original = None
        draft = draft_by_lead.get(lead_id)
        replies_threads.append({
            "lead_id": lead_id,
            "business_name": latest["business_name"],
            "phone": latest["phone"],
            "lead_status": lead.status if lead else "",
            "messages": chronological,
            "message_count": len(chronological),
            "unread_count": sum(1 for item in chronological if item["unread"]),
            "latest_message": latest,
            "latest_at": latest["created_at"],
            "original_message": original,
            "draft": serialize_draft(draft) if draft else None,
        })
    replies_threads.sort(key=lambda x: x["latest_at"], reverse=True)
    return {
        "followups_due": followups_due[:50],
        "followups_due_count": len(followups_due),
        "failed_sends": failed,
        "recent_replies": replies,
        "replies_inbox": replies_inbox,
        "replies_threads": replies_threads,
        "replies_unread_count": replies_unread_count,
        "unread_count": replies_unread_count,
        "pending_drafts": pending_drafts,
        "webhook": webhook_summary(),
        "recent_webhook_events": [
            {
                "id": event.id, "event_type": event.event_type,
                "lead_id": event.lead_id, "detail": event.detail,
                "created_at": event.created_at.isoformat(),
            }
            for event in LeadWebhookEvent.objects.all()[:10]
        ],
        "generated_at": now.isoformat(),
    }


def serialize_ai_message(message: LeadAIMessage) -> dict:
    return {
        "id": message.id, "lead_id": message.lead_id,
        "business_name": message.lead.business_name,
        "phone_whatsapp": message.lead.phone_whatsapp,
        "country": message.lead.country, "city": message.lead.city,
        "niche": message.lead.niche, "service_needed": message.lead.service_needed,
        "problem": message.lead.problem, "kind": message.kind,
        "provider": message.provider, "model": message.model,
        "source": message.source, "prompt": message.prompt,
        "output": message.output, "status": message.status,
        "error": message.error,
        "approved_at": message.approved_at.isoformat() if message.approved_at else None,
        "sent_at": message.sent_at.isoformat() if message.sent_at else None,
        "created_at": message.created_at.isoformat(),
    }


def _ai_queue() -> list:
    return [
        serialize_ai_message(message)
        for message in LeadAIMessage.objects.select_related("lead").filter(
            status__in=[LeadAIMessage.QueueStatus.PENDING, LeadAIMessage.QueueStatus.APPROVED, LeadAIMessage.QueueStatus.FAILED]
        )[:100]
    ]


def _facets() -> dict:
    def values(field):
        return list(
            Lead.objects.exclude(**{field: ""})
            .values_list(field, flat=True)
            .distinct()
            .order_by(field)[:200]
        )

    return {
        "countries": values("country"),
        "niches": values("niche"),
        "campaigns": values("campaign"),
        "languages": values("language"),
        "import_batches": [
            {
                "id": batch.id,
                "filename": batch.filename,
                "campaign": batch.campaign,
                "imported_at": batch.imported_at.isoformat(),
                "created_count": batch.created_count,
                "total_rows": batch.total_rows,
            }
            for batch in LeadImportBatch.objects.all()[:50]
        ],
    }


@api_view(["GET", "POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser, MultiPartParser])
def admin_leads_list_view(request):
    if request.method == "POST":
        business_name = str(request.data.get("business_name") or "").strip()
        if not business_name:
            return Response(
                {"detail": "Business name is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        phone = str(request.data.get("phone_whatsapp") or "").strip()
        if _duplicate_exists(business_name, phone):
            return Response(
                {"detail": "A lead with this phone number and business name already exists."},
                status=status.HTTP_409_CONFLICT,
            )
        lead = Lead(business_name=business_name)
        _apply_lead_fields(lead, request.data)
        fill_default_followups(lead)
        try:
            lead.save()
        except IntegrityError:
            return Response(
                {"detail": "A lead with this phone number and business name already exists."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(serialize_lead(lead), status=status.HTTP_201_CREATED)

    qs = _filtered_leads(request.query_params)
    try:
        page = max(1, int(request.query_params.get("page", 1)))
    except ValueError:
        page = 1
    try:
        page_size = min(200, max(1, int(request.query_params.get("page_size", 50))))
    except ValueError:
        page_size = 50
    total = qs.count()
    pages = max(1, (total + page_size - 1) // page_size)
    page = min(page, pages)
    start = (page - 1) * page_size
    results = [serialize_lead(lead) for lead in qs[start : start + page_size]]
    return Response(
        {
            "results": results,
            "count": total,
            "page": page,
            "pages": pages,
            "page_size": page_size,
            "stats": _lead_stats(),
            "facets": _facets(),
            "alerts": _lead_alerts(),
            "ai_queue": _ai_queue(),
            "ai": ai_summary(),
        }
    )


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser, MultiPartParser])
def admin_lead_detail_view(request, pk):
    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return Response({"detail": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        data = serialize_lead(lead)
        data["logs"] = [
            {
                "id": log.id,
                "result": log.result,
                "channel": log.channel,
                "detail": log.detail,
                "user": log.user.email if log.user else None,
                "created_at": log.created_at.isoformat(),
            }
            for log in lead.send_logs.select_related("user")[:50]
        ]
        data["reply_drafts"] = [
            serialize_draft(draft) for draft in lead.reply_drafts.all()[:30]
        ]
        data["conversation"] = [
            {"id": e.id, "body": e.body, "created_at": e.created_at.isoformat(),
             **{k:v for k,v in extract_message_content((e.payload or {}).get("payload") or {}).items() if k!="media_url"},
             "media_proxy_url": f"/api/admin/leads/replies/{e.id}/media" if extract_message_content((e.payload or {}).get("payload") or {}).get("media_url") else ""}
            for e in lead.webhook_events.filter(event_type="message", processed=True).order_by("created_at","id")[:100]
            if not ((e.payload or {}).get("payload") or {}).get("fromMe")
        ]
        data["ai_messages"] = [
            serialize_ai_message(message) for message in lead.ai_messages.select_related("lead")[:30]
        ]
        return Response(data)

    if request.method == "DELETE":
        lead.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    old_status = lead.status
    _apply_lead_fields(lead, request.data)
    if not lead.business_name.strip():
        return Response(
            {"detail": "Business name is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if _duplicate_exists(lead.business_name, lead.phone_whatsapp, exclude_id=lead.id):
        return Response(
            {"detail": "Another lead with this phone number and business name already exists."},
            status=status.HTTP_409_CONFLICT,
        )
    # Manual mark-sent / mark-not-sent bookkeeping.
    if lead.status == Lead.Status.SENT and old_status != Lead.Status.SENT:
        lead.sent_at = lead.sent_at or timezone.now()
        lead.last_error = ""
        lead.save()
        LeadSendLog.objects.create(
            lead=lead, user=request.user, channel="manual",
            result=LeadSendLog.Result.MANUAL_SENT,
            detail="Marked sent manually from admin.",
            message_preview=lead.first_message[:500],
        )
    else:
        if lead.status in {Lead.Status.NEW, Lead.Status.QUEUED} and old_status == Lead.Status.SENT:
            lead.sent_at = None
        lead.save()
    return Response(serialize_lead(lead))


def _rows_from_csv(raw: bytes) -> list[dict]:
    text = raw.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    return [dict(row) for row in reader]


def _rows_from_xlsx(raw: bytes) -> list[dict]:
    from openpyxl import load_workbook

    workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(cell or "").strip() for cell in rows[0]]
    result = []
    for row in rows[1:]:
        if row is None or all(cell is None or str(cell).strip() == "" for cell in row):
            continue
        result.append(
            {headers[i]: ("" if cell is None else str(cell)) for i, cell in enumerate(row) if i < len(headers)}
        )
    workbook.close()
    return result


def _normalize_row(row: dict) -> dict:
    normalized = {}
    for key, value in row.items():
        if key is None:
            continue
        header = str(key).strip().lower().replace(" ", "_").replace("-", "_")
        field = HEADER_ALIASES.get(header)
        if field and field not in normalized:
            normalized[field] = "" if value is None else str(value).strip()
    return normalized


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([MultiPartParser, FormParser])
def admin_leads_import_view(request):
    upload = request.FILES.get("file")
    if not upload:
        return Response(
            {"detail": "Choose a CSV or Excel (.xlsx) file to import."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    preview = str(request.data.get("preview") or "").lower() in {"1", "true", "yes"}
    default_campaign = str(request.data.get("campaign") or "").strip()
    name = (upload.name or "").lower()
    raw = upload.read()
    try:
        if name.endswith(".xlsx"):
            rows = _rows_from_xlsx(raw)
        elif name.endswith(".csv") or name.endswith(".txt"):
            rows = _rows_from_csv(raw)
        else:
            return Response(
                {"detail": "Only .csv and .xlsx files are supported."},
                status=status.HTTP_400_BAD_REQUEST,
            )
    except Exception as exc:  # unreadable file
        return Response(
            {"detail": f"Could not read this file: {exc}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    batch = None
    if not preview:
        batch = LeadImportBatch.objects.create(
            filename=upload.name or "", campaign=default_campaign,
            total_rows=len(rows),
        )
    created = duplicates = invalid = 0
    errors = []
    seen_in_file = set()
    preview_rows = []
    for index, raw_row in enumerate(rows, start=2):
        row = _normalize_row(raw_row)
        business_name = row.get("business_name", "").strip()
        phone = row.get("phone_whatsapp", "").strip()
        if not business_name:
            invalid += 1
            if len(errors) < 20:
                errors.append({"row": index, "error": "Missing business name."})
            continue
        digits = normalize_phone(phone)
        dedupe_key = (digits, " ".join(business_name.lower().split()))
        if digits and (dedupe_key in seen_in_file or _duplicate_exists(business_name, phone)):
            duplicates += 1
            if len(errors) < 20:
                errors.append(
                    {"row": index, "error": f"Duplicate skipped: {business_name} ({phone})."}
                )
            continue
        seen_in_file.add(dedupe_key)
        lead = Lead(business_name=business_name)
        _apply_lead_fields(lead, row)
        if not lead.campaign and default_campaign:
            lead.campaign = default_campaign
        # Import never sends: imported leads always start as new unless the
        # file explicitly carries a non-send status like opted_out/replied.
        if lead.status in {Lead.Status.QUEUED, Lead.Status.SENT, Lead.Status.FAILED}:
            lead.status = Lead.Status.NEW
        fill_default_followups(lead)
        if batch is not None:
            lead.import_batch = batch
            lead.imported_at = batch.imported_at
            lead.imported_at_is_estimated = False
        if preview:
            created += 1
            if len(preview_rows) < 10:
                preview_rows.append(
                    {
                        "business_name": lead.business_name,
                        "phone_whatsapp": lead.phone_whatsapp,
                        "country": lead.country,
                        "city": lead.city,
                        "niche": lead.niche,
                        "campaign": lead.campaign,
                        "priority": lead.priority,
                    }
                )
            continue
        try:
            lead.save()
            created += 1
        except IntegrityError:
            duplicates += 1

    if batch is not None:
        batch.created_count = created
        batch.duplicates_skipped = duplicates
        batch.invalid_rows = invalid
        batch.save(update_fields=["created_count", "duplicates_skipped", "invalid_rows"])
    return Response(
        {
            "preview": preview,
            "import_batch": (
                {
                    "id": batch.id,
                    "filename": batch.filename,
                    "campaign": batch.campaign,
                    "imported_at": batch.imported_at.isoformat(),
                    "created_count": batch.created_count,
                }
                if batch is not None else None
            ),
            "imported_at": batch.imported_at.isoformat() if batch is not None else None,
            "total_rows": len(rows),
            "created": created,
            "would_create": created if preview else None,
            "duplicates_skipped": duplicates,
            "invalid_rows": invalid,
            "errors": errors,
            "preview_rows": preview_rows,
        }
    )


@api_view(["GET"])
@permission_classes([IsSuperUser])
def admin_leads_export_view(request):
    fmt = (request.query_params.get("export_format") or "csv").lower()
    leads = _filtered_leads(request.query_params)[:5000]
    rows = []
    for lead in leads:
        data = serialize_lead(lead)
        row = {field: data.get(field) or "" for field in EXPORT_FIELDS}
        row["service_tags"] = ", ".join(data.get("service_tags") or [])
        rows.append(row)
    stamp = timezone.now().strftime("%Y%m%d-%H%M")
    if fmt == "xlsx":
        from openpyxl import Workbook

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "WhatsApp leads"
        sheet.append(EXPORT_FIELDS)
        for row in rows:
            sheet.append([row[field] for field in EXPORT_FIELDS])
        buffer = io.BytesIO()
        workbook.save(buffer)
        response = HttpResponse(
            buffer.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = f'attachment; filename="whatsapp-leads-{stamp}.xlsx"'
        return response
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=EXPORT_FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    response = HttpResponse(buffer.getvalue(), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="whatsapp-leads-{stamp}.csv"'
    return response


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_settings_view(request):
    settings_obj = LeadSettings.load()
    if request.method in {"PUT", "PATCH"}:
        try:
            if "daily_limit" in request.data:
                settings_obj.daily_limit = max(1, min(500, int(request.data["daily_limit"])))
            if "min_delay_seconds" in request.data:
                settings_obj.min_delay_seconds = max(5, min(3600, int(request.data["min_delay_seconds"])))
            if "max_delay_seconds" in request.data:
                settings_obj.max_delay_seconds = max(5, min(3600, int(request.data["max_delay_seconds"])))
            if "waha_base_url" in request.data:
                url = str(request.data.get("waha_base_url") or "").strip().rstrip("/")
                if url and not url.startswith(("https://", "http://")):
                    return Response({"detail": "WAHA URL must start with https://"}, status=status.HTTP_400_BAD_REQUEST)
                settings_obj.waha_base_url = url
            if "waha_session" in request.data:
                settings_obj.waha_session = str(request.data.get("waha_session") or "").strip() or "default"
            if request.data.get("clear_waha_api_key"):
                settings_obj.set_waha_api_key("")
            elif str(request.data.get("waha_api_key") or "").strip():
                settings_obj.set_waha_api_key(str(request.data["waha_api_key"]))
            if "ai_provider" in request.data:
                provider = str(request.data.get("ai_provider") or "openai").strip().lower()
                if provider not in {"openai", "gemini", "openai_compatible", "template"}:
                    return Response({"detail": "AI provider must be openai, gemini, openai_compatible or template."}, status=status.HTTP_400_BAD_REQUEST)
                settings_obj.ai_provider = provider
            if "ai_model" in request.data:
                settings_obj.ai_model = str(request.data.get("ai_model") or "").strip()
            if "ai_base_url" in request.data:
                base_url = str(request.data.get("ai_base_url") or "").strip().rstrip("/")
                if base_url and not base_url.startswith(("https://", "http://")):
                    return Response({"detail": "AI base URL must start with https://"}, status=status.HTTP_400_BAD_REQUEST)
                settings_obj.ai_base_url = base_url
            if request.data.get("clear_ai_api_key"):
                settings_obj.set_ai_api_key("")
            elif str(request.data.get("ai_api_key") or "").strip():
                settings_obj.set_ai_api_key(str(request.data["ai_api_key"]))
        except (TypeError, ValueError):
            return Response(
                {"detail": "Settings values must be numbers."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if settings_obj.max_delay_seconds < settings_obj.min_delay_seconds:
            settings_obj.max_delay_seconds = settings_obj.min_delay_seconds
        settings_obj.save()
        # Saving settings must NEVER touch the WAHA session: updating its
        # config restarts it briefly. Webhook repair is an explicit admin
        # action at a time the user chooses (or manual WAHA dashboard setup).
    stats = _lead_stats()
    return Response(
        {
            "daily_limit": settings_obj.daily_limit,
            "min_delay_seconds": settings_obj.min_delay_seconds,
            "max_delay_seconds": settings_obj.max_delay_seconds,
            "sent_today": stats["sent_today"],
            "remaining_today": stats["remaining_today"],
            "waha_base_url": waha_config()["base_url"],
            "waha_session": waha_config()["session"],
            "waha_api_key_set": bool(waha_config()["api_key"]),
            "waha_api_key_masked": "********" if waha_config()["api_key"] else "",
            "waha_source": waha_config()["source"],
            "waha_api_key_source": waha_config()["api_key_source"],
            "webhook": webhook_summary(),
            "ai": ai_summary(),
        }
    )


@api_view(["GET"])
@permission_classes([IsSuperUser])
def admin_waha_status_view(request):
    return Response({**waha_status(), "webhook": webhook_summary()})


@api_view(["POST"])
@permission_classes([IsSuperUser])
def admin_waha_test_view(request):
    result = waha_status()
    result["ok"] = result["configured"] and result["status"] != "unreachable"
    result["webhook"] = webhook_summary()
    return Response(result)


@api_view(["POST"])
@permission_classes([IsSuperUser])
def admin_waha_session_view(request):
    action = str(request.data.get("action") or "")
    if action not in {"start", "restart", "stop"}:
        return Response({"detail": "Action must be start, restart or stop."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        waha_session_action(action)
    except WahaError as exc:
        return Response({"detail": str(exc), **waha_status()}, status=status.HTTP_502_BAD_GATEWAY)
    return Response(waha_status())


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_waha_webhook_secret_view(request):
    """Reveal the stored webhook HMAC key for MANUAL WAHA dashboard setup.

    Superuser-only, fetched only when the admin clicks the reveal/copy
    button, never logged and never included in any other response. This does
    not contact WAHA at all, so the session is not disturbed. The existing
    secret is returned as-is (not rotated) so a manually pasted key matches
    what this backend verifies.
    """
    settings_obj = LeadSettings.load()
    response = Response({
        "url": webhook_public_url(),
        "events": WEBHOOK_EVENTS,
        "hmac_key": settings_obj.ensure_webhook_secret(),
    })
    response["Cache-Control"] = "no-store"
    return response


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_waha_webhook_view(request):
    """One-click webhook repair/test. Secret is generated server-side."""
    action = str(request.data.get("action") or "configure").strip().lower()
    if action in {"configure", "repair"}:
        try:
            result = configure_waha_webhook()
        except WahaError as exc:
            return Response(
                {"ok": False, "detail": str(exc), "webhook": webhook_summary(), **waha_status()},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        return Response({**result, **waha_status(), "webhook": webhook_summary()})
    if action == "test":
        settings_obj = LeadSettings.load()
        secret = settings_obj.ensure_webhook_secret()
        data = {
            "id": f"evt_dashboard_test_{int(time.time() * 1000)}",
            "timestamp": int(time.time() * 1000),
            "event": "session.status",
            "session": waha_config()["session"],
            "payload": {"name": waha_config()["session"], "status": "WEBHOOK_TEST"},
        }
        raw = json.dumps(data, separators=(",", ":")).encode()
        signature = hmac.new(secret.encode(), raw, hashlib.sha512).hexdigest()
        if not verify_waha_signature(raw, signature, secret):
            return Response({"ok": False, "detail": "Webhook signature self-test failed.", "webhook": webhook_summary()}, status=500)
        result = process_waha_event(data)
        return Response({
            "ok": True,
            "detail": "Signed webhook test received and stored. HMAC verification is working.",
            "test_event": result,
            **waha_status(),
            "webhook": webhook_summary(),
        })
    return Response({"detail": "Action must be configure, repair or test."}, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@require_POST
def waha_webhook_view(request):
    """Public WAHA receiver. Only HMAC-SHA512 signed deliveries are accepted."""
    raw = request.body or b""
    if len(raw) > 1_000_000:
        return JsonResponse({"ok": False, "detail": "Payload too large."}, status=413)
    settings_obj = LeadSettings.load()
    secret = settings_obj.get_webhook_secret()
    signature = request.headers.get("X-Webhook-Hmac", "")
    algorithm = request.headers.get("X-Webhook-Hmac-Algorithm", "sha512")
    if not verify_waha_signature(raw, signature, secret, algorithm):
        # Keep this separate from webhook_last_error: an unsigned probe or
        # stale retry must not make a healthy signed WAHA setup look broken.
        # The next valid signed event clears it automatically.
        from django.utils import timezone as dj_timezone
        reason = (
            "Rejected an unsigned webhook (missing X-Webhook-Hmac header)."
            if not signature else
            f"Rejected a webhook with an invalid HMAC signature (algorithm header: {algorithm or 'missing'})."
        )
        settings_obj.webhook_last_rejected_at = dj_timezone.now()
        settings_obj.webhook_last_rejected_reason = reason
        settings_obj.save(update_fields=["webhook_last_rejected_at", "webhook_last_rejected_reason", "updated_at"])
        return JsonResponse({"ok": False, "detail": "Invalid webhook signature."}, status=401)
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"ok": False, "detail": "Invalid JSON."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"ok": False, "detail": "Invalid webhook payload."}, status=400)
    return JsonResponse(process_waha_event(data))


def _send_one_lead(lead: Lead, user) -> tuple[bool, str]:
    """Send via WAHA, update lead + audit log. Returns (ok, detail)."""
    if lead.status == Lead.Status.OPTED_OUT:
        LeadSendLog.objects.create(
            lead=lead, user=user, channel="waha",
            result=LeadSendLog.Result.SKIPPED,
            detail="Opted out leads are never messaged.",
        )
        return False, "Lead has opted out and will not be messaged."
    try:
        waha_send_text(lead.phone_whatsapp, lead.first_message)
    except WahaError as exc:
        lead.status = Lead.Status.FAILED
        lead.last_error = str(exc)
        lead.save(update_fields=["status", "last_error", "updated_at"])
        LeadSendLog.objects.create(
            lead=lead, user=user, channel="waha",
            result=LeadSendLog.Result.FAILED, detail=str(exc),
            message_preview=lead.first_message[:500],
        )
        return False, str(exc)
    lead.status = Lead.Status.SENT
    lead.sent_at = timezone.now()
    lead.system_sent_at = lead.system_sent_at or lead.sent_at
    lead.last_outbound_message = lead.first_message
    lead.last_error = ""
    lead.save(update_fields=["status", "sent_at", "system_sent_at", "last_outbound_message", "last_error", "updated_at"])
    LeadSendLog.objects.create(
        lead=lead, user=user, channel="waha",
        result=LeadSendLog.Result.SENT, detail="Sent via WAHA.",
        message_preview=lead.first_message[:500],
    )
    return True, "Message sent."


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_send_view(request, pk):
    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return Response({"detail": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)
    if lead.status == Lead.Status.OPTED_OUT:
        return Response(
            {"detail": "This lead has opted out. Opted out leads are never messaged."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if not lead.first_message.strip():
        return Response(
            {"detail": "Write the first message before sending."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if not normalize_phone(lead.phone_whatsapp):
        return Response(
            {"detail": "This lead has no WhatsApp number."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    force = str(request.data.get("force") or "").lower() in {"1", "true", "yes"}
    if lead.status == Lead.Status.SENT and not force:
        return Response(
            {"detail": "This lead was already sent a message. Confirm again to resend.", "code": "already_sent"},
            status=status.HTTP_409_CONFLICT,
        )
    if not waha_configured():
        return Response(
            {"detail": "WAHA is not configured yet. Fill the connection settings in WhatsApp Leads."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    ok, detail = _send_one_lead(lead, request.user)
    lead.refresh_from_db()
    return Response(
        {"ok": ok, "detail": detail, "lead": serialize_lead(lead)},
        status=status.HTTP_200_OK if ok else status.HTTP_502_BAD_GATEWAY,
    )



def _send_ai_message(message: LeadAIMessage, user) -> tuple[bool, str]:
    lead = message.lead
    if message.status != LeadAIMessage.QueueStatus.APPROVED:
        return False, "Approve the AI message first. Nothing is auto-sent."
    if lead.status == Lead.Status.OPTED_OUT:
        message.status = LeadAIMessage.QueueStatus.REJECTED
        message.error = "Lead opted out."
        message.save(update_fields=["status", "error", "updated_at"])
        return False, "Lead has opted out and will not be messaged."
    if message.kind.startswith("followup"):
        if not lead.system_sent_at:
            return False, "Follow-ups only go to leads messaged through this system."
        if lead.status not in FOLLOWUP_ACTIVE_STATUSES:
            return False, f"Follow-up stopped because lead status is {lead.status}."
    if _lead_stats()["remaining_today"] <= 0:
        return False, "Daily sending limit reached. Resume tomorrow or raise the limit."
    if not waha_configured():
        return False, "WAHA is not configured yet. Fill the connection settings in WhatsApp Leads."
    try:
        waha_send_text(lead.phone_whatsapp, message.output)
    except WahaError as exc:
        message.status = LeadAIMessage.QueueStatus.FAILED
        message.error = str(exc)
        message.save(update_fields=["status", "error", "updated_at"])
        lead.last_error = str(exc)
        if message.kind == "first":
            lead.status = Lead.Status.FAILED
        lead.save(update_fields=["status", "last_error", "updated_at"])
        LeadSendLog.objects.create(
            lead=lead, user=user, channel="waha", result=LeadSendLog.Result.FAILED,
            detail=f"AI {message.kind} message #{message.id} failed: {exc}",
            message_preview=message.output[:500],
        )
        return False, str(exc)
    now = timezone.now()
    message.status = LeadAIMessage.QueueStatus.SENT
    message.sent_at = now
    message.error = ""
    message.save(update_fields=["status", "sent_at", "error", "updated_at"])
    if message.kind == "first":
        lead.first_message = message.output
        lead.status = Lead.Status.SENT
        lead.sent_at = now
        lead.system_sent_at = now
    elif message.kind.startswith("followup"):
        lead.followup_step = min(3, lead.followup_step + 1)
        setattr(lead, {
            "followup_day2": "followup_day2_message",
            "followup_day5": "followup_day5_message",
            "followup_day10": "followup_day10_message",
        }[message.kind], message.output)
    lead.last_outbound_message = message.output
    lead.last_error = ""
    lead.save()
    LeadSendLog.objects.create(
        lead=lead, user=user, channel="waha", result=LeadSendLog.Result.SENT,
        detail=f"Approved AI {message.kind} message #{message.id} sent via WAHA ({message.source}).",
        message_preview=message.output[:500],
    )
    return True, "Approved message sent."


@api_view(["GET", "POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_ai_queue_view(request):
    if request.method == "GET":
        return Response({"queue": _ai_queue(), "ai": ai_summary()})
    kind = str(request.data.get("kind") or "first").strip().lower()
    if kind not in {"first", "followup", "followup_day2", "followup_day5", "followup_day10"}:
        return Response({"detail": "Kind must be first or followup."}, status=status.HTTP_400_BAD_REQUEST)
    raw_ids = request.data.get("lead_ids") or []
    try:
        lead_ids = [int(value) for value in raw_ids]
    except (TypeError, ValueError):
        return Response({"detail": "lead_ids must be a list of lead ids."}, status=status.HTTP_400_BAD_REQUEST)
    if kind.startswith("followup") and not lead_ids:
        lead_ids = [
            lead.id for lead in Lead.objects.filter(
                status__in=FOLLOWUP_ACTIVE_STATUSES, system_sent_at__isnull=False, followup_step__lt=3
            ) if _followup_state(lead)["followup_due"]
        ]
    if not lead_ids:
        return Response({"detail": "Select at least one lead."}, status=status.HTTP_400_BAD_REQUEST)
    created, excluded = [], []
    leads = {lead.id: lead for lead in Lead.objects.filter(pk__in=lead_ids)}
    for lead_id in lead_ids:
        lead = leads.get(lead_id)
        if lead is None:
            excluded.append({"id": lead_id, "reason": "Lead not found."})
            continue
        if lead.status == Lead.Status.OPTED_OUT:
            excluded.append({"id": lead_id, "reason": "Opted out, never messaged."})
            continue
        if not normalize_phone(lead.phone_whatsapp):
            excluded.append({"id": lead_id, "reason": "No WhatsApp number."})
            continue
        if kind == "first":
            if lead.status not in SENDABLE_STATUSES:
                excluded.append({"id": lead_id, "reason": f"Status is {lead.status}."})
                continue
            message_kind = "first"
        else:
            if not lead.system_sent_at:
                excluded.append({"id": lead_id, "reason": "Not messaged through this system, so no follow-up."})
                continue
            if lead.status not in FOLLOWUP_ACTIVE_STATUSES:
                excluded.append({"id": lead_id, "reason": f"Follow-up stopped, status is {lead.status}."})
                continue
            if lead.followup_step >= 3:
                excluded.append({"id": lead_id, "reason": "All follow-ups are done."})
                continue
            if not _followup_state(lead)["followup_due"]:
                excluded.append({"id": lead_id, "reason": "Follow-up is not due yet."})
                continue
            message_kind = f"followup_day{FOLLOWUP_OFFSETS_DAYS[lead.followup_step]}"
        existing = LeadAIMessage.objects.filter(
            lead=lead, kind=message_kind,
            status__in=[LeadAIMessage.QueueStatus.PENDING, LeadAIMessage.QueueStatus.APPROVED],
        ).first()
        if existing:
            excluded.append({"id": lead_id, "reason": f"AI message #{existing.id} is already in the approval queue."})
            continue
        created.append(serialize_ai_message(generate_ai_message(lead, message_kind, user=request.user)))
    return Response(
        {"created": created, "excluded": excluded, "queue": _ai_queue(), "ai": ai_summary()},
        status=status.HTTP_201_CREATED if created else status.HTTP_400_BAD_REQUEST,
    )


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_ai_message_view(request, message_id):
    try:
        message = LeadAIMessage.objects.select_related("lead").get(pk=message_id)
    except LeadAIMessage.DoesNotExist:
        return Response({"detail": "AI message not found."}, status=status.HTTP_404_NOT_FOUND)
    action = str(request.data.get("action") or "").strip().lower()
    if action == "edit":
        if message.status == LeadAIMessage.QueueStatus.SENT:
            return Response({"detail": "A sent message cannot be edited."}, status=status.HTTP_400_BAD_REQUEST)
        output = str(request.data.get("output") or "").strip()
        if not output:
            return Response({"detail": "Message cannot be empty."}, status=status.HTTP_400_BAD_REQUEST)
        message.output = output[:1600]
        message.save(update_fields=["output", "updated_at"])
        return Response({"message": serialize_ai_message(message), "queue": _ai_queue()})
    if action == "regenerate":
        if message.status == LeadAIMessage.QueueStatus.SENT:
            return Response({"detail": "A sent message cannot be regenerated."}, status=status.HTTP_400_BAD_REQUEST)
        message.status = LeadAIMessage.QueueStatus.REJECTED
        message.save(update_fields=["status", "updated_at"])
        fresh = generate_ai_message(message.lead, message.kind, user=request.user)
        return Response({"message": serialize_ai_message(fresh), "queue": _ai_queue(), "ai": ai_summary()})
    if action == "approve":
        if message.status not in {LeadAIMessage.QueueStatus.PENDING, LeadAIMessage.QueueStatus.FAILED}:
            return Response({"detail": f"Cannot approve a message that is {message.status}."}, status=status.HTTP_400_BAD_REQUEST)
        output = str(request.data.get("output") or "").strip()
        if output:
            message.output = output[:1600]
        message.status = LeadAIMessage.QueueStatus.APPROVED
        message.approved_by = request.user
        message.approved_at = timezone.now()
        message.error = ""
        message.save()
        return Response({"message": serialize_ai_message(message), "queue": _ai_queue()})
    if action == "reject":
        if message.status == LeadAIMessage.QueueStatus.SENT:
            return Response({"detail": "A sent message cannot be rejected."}, status=status.HTTP_400_BAD_REQUEST)
        message.status = LeadAIMessage.QueueStatus.REJECTED
        message.save(update_fields=["status", "updated_at"])
        return Response({"message": serialize_ai_message(message), "queue": _ai_queue()})
    if action == "send":
        ok, detail = _send_ai_message(message, request.user)
        message.refresh_from_db()
        return Response(
            {"ok": ok, "detail": detail, "message": serialize_ai_message(message), "queue": _ai_queue()},
            status=status.HTTP_200_OK if ok else status.HTTP_400_BAD_REQUEST,
        )
    return Response({"detail": "Action must be edit, regenerate, approve, reject or send."}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_ai_send_approved_view(request):
    confirm = str(request.data.get("confirm") or "").lower() in {"1", "true", "yes"}
    if not confirm:
        return Response({"detail": "Sending approved messages needs explicit confirmation."}, status=status.HTTP_400_BAD_REQUEST)
    if not waha_configured():
        return Response({"detail": "WAHA is not configured yet."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    if LeadBulkSendJob.objects.filter(status=LeadBulkSendJob.JobStatus.RUNNING).exists():
        return Response({"detail": "A send job is already running. Pause or stop it first."}, status=status.HTTP_409_CONFLICT)
    remaining = _lead_stats()["remaining_today"]
    if remaining <= 0:
        return Response({"detail": "Daily sending limit already reached today."}, status=status.HTTP_400_BAD_REQUEST)
    raw_ids = request.data.get("message_ids") or []
    try:
        message_ids = [int(value) for value in raw_ids]
    except (TypeError, ValueError):
        return Response({"detail": "message_ids must be a list."}, status=status.HTTP_400_BAD_REQUEST)
    qs = LeadAIMessage.objects.select_related("lead").filter(status=LeadAIMessage.QueueStatus.APPROVED).order_by("created_at")
    if message_ids:
        qs = qs.filter(pk__in=message_ids)
    messages = list(qs[:remaining])
    if not messages:
        return Response({"detail": "No approved AI messages are waiting."}, status=status.HTTP_400_BAD_REQUEST)
    settings_obj = LeadSettings.load()
    job = LeadBulkSendJob.objects.create(
        lead_ids=[message.lead_id for message in messages],
        ai_message_ids=[message.id for message in messages],
        daily_limit=settings_obj.daily_limit,
        min_delay_seconds=settings_obj.min_delay_seconds,
        max_delay_seconds=settings_obj.max_delay_seconds,
        created_by=request.user,
    )
    _start_job_thread(job.id)
    return Response({"job": serialize_job(job), "queued": len(messages)}, status=status.HTTP_201_CREATED)


def serialize_job(job: LeadBulkSendJob) -> dict:
    return {
        "id": job.id,
        "status": job.status,
        "total": len(job.lead_ids or []),
        "ai_message_ids": job.ai_message_ids or [],
        "current_index": job.current_index,
        "sent_count": job.sent_count,
        "failed_count": job.failed_count,
        "skipped_count": job.skipped_count,
        "daily_limit": job.daily_limit,
        "min_delay_seconds": job.min_delay_seconds,
        "max_delay_seconds": job.max_delay_seconds,
        "last_error": job.last_error,
        "created_at": job.created_at.isoformat(),
        "updated_at": job.updated_at.isoformat(),
    }


def _run_bulk_job(job_id: int) -> None:
    """Background thread: sequential sends, random human delay, pause/stop
    flag and daily limit checked between every send."""
    close_old_connections()
    try:
        while True:
            job = LeadBulkSendJob.objects.get(pk=job_id)
            if job.status != LeadBulkSendJob.JobStatus.RUNNING:
                return
            lead_ids = job.lead_ids or []
            if job.current_index >= len(lead_ids):
                job.status = LeadBulkSendJob.JobStatus.COMPLETED
                job.save(update_fields=["status", "updated_at"])
                return
            stats = _lead_stats()
            if stats["remaining_today"] <= 0:
                job.status = LeadBulkSendJob.JobStatus.PAUSED
                job.last_error = (
                    f"Daily limit of {job.daily_limit} reached. "
                    "Resume tomorrow or raise the limit in settings."
                )
                job.save(update_fields=["status", "last_error", "updated_at"])
                return
            lead_id = lead_ids[job.current_index]
            lead = Lead.objects.filter(pk=lead_id).first()
            ai_message_id = (job.ai_message_ids or [None] * len(lead_ids))[job.current_index] if job.ai_message_ids else None
            if ai_message_id:
                ai_message = LeadAIMessage.objects.select_related("lead").filter(pk=ai_message_id).first()
                if ai_message is None:
                    job.skipped_count += 1
                else:
                    ok, _detail = _send_ai_message(ai_message, job.created_by)
                    if ok:
                        job.sent_count += 1
                    else:
                        job.failed_count += 1
            elif lead is None or lead.status not in SENDABLE_STATUSES:
                job.skipped_count += 1
                if lead is not None:
                    LeadSendLog.objects.create(
                        lead=lead, user=job.created_by, channel="waha",
                        result=LeadSendLog.Result.SKIPPED,
                        detail=f"Skipped in bulk send: status is {lead.status}.",
                    )
            elif not lead.first_message.strip() or not normalize_phone(lead.phone_whatsapp):
                job.skipped_count += 1
                LeadSendLog.objects.create(
                    lead=lead, user=job.created_by, channel="waha",
                    result=LeadSendLog.Result.SKIPPED,
                    detail="Skipped in bulk send: missing message or WhatsApp number.",
                )
            else:
                ok, _detail = _send_one_lead(lead, job.created_by)
                if ok:
                    job.sent_count += 1
                else:
                    job.failed_count += 1
            job.current_index += 1
            job.save(
                update_fields=[
                    "current_index", "sent_count", "failed_count",
                    "skipped_count", "updated_at",
                ]
            )
            if job.current_index >= len(lead_ids):
                continue
            delay = random.uniform(job.min_delay_seconds, job.max_delay_seconds)
            waited = 0.0
            while waited < delay:
                time.sleep(min(2.0, delay - waited))
                waited += 2.0
                current = LeadBulkSendJob.objects.filter(pk=job_id).values_list(
                    "status", flat=True
                ).first()
                if current != LeadBulkSendJob.JobStatus.RUNNING:
                    return
    except Exception as exc:  # keep the job row honest if the thread dies
        LeadBulkSendJob.objects.filter(pk=job_id).update(
            status=LeadBulkSendJob.JobStatus.FAILED, last_error=str(exc)[:1000]
        )
    finally:
        close_old_connections()


def _start_job_thread(job_id: int) -> None:
    threading.Thread(target=_run_bulk_job, args=(job_id,), daemon=True).start()


@api_view(["GET", "POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_leads_bulk_send_view(request):
    if request.method == "GET":
        jobs = LeadBulkSendJob.objects.all()[:10]
        return Response({"jobs": [serialize_job(job) for job in jobs]})

    confirm = str(request.data.get("confirm") or "").lower() in {"1", "true", "yes"}
    if not confirm:
        return Response(
            {"detail": "Bulk send needs explicit confirmation."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    raw_ids = request.data.get("lead_ids") or []
    try:
        lead_ids = [int(value) for value in raw_ids]
    except (TypeError, ValueError):
        return Response(
            {"detail": "lead_ids must be a list of lead ids."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if not lead_ids:
        return Response(
            {"detail": "Select at least one lead."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if not waha_configured():
        return Response(
            {"detail": "WAHA is not configured yet. Fill the connection settings in WhatsApp Leads."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    active = LeadBulkSendJob.objects.filter(
        status=LeadBulkSendJob.JobStatus.RUNNING
    ).first()
    if active:
        return Response(
            {"detail": "A bulk send is already running. Pause or stop it first.", "job": serialize_job(active)},
            status=status.HTTP_409_CONFLICT,
        )
    settings_obj = LeadSettings.load()
    stats = _lead_stats()
    if stats["remaining_today"] <= 0:
        return Response(
            {"detail": f"Daily limit of {settings_obj.daily_limit} already reached today."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    # Only sendable leads enter the job; opted out / already contacted are
    # reported back as excluded so the admin sees exactly what will happen.
    leads = {lead.id: lead for lead in Lead.objects.filter(pk__in=lead_ids)}
    sendable_ids, excluded = [], []
    for lead_id in lead_ids:
        lead = leads.get(lead_id)
        if lead is None:
            excluded.append({"id": lead_id, "reason": "Lead not found."})
        elif lead.status == Lead.Status.OPTED_OUT:
            excluded.append({"id": lead_id, "reason": "Opted out, never messaged."})
        elif lead.status not in SENDABLE_STATUSES:
            excluded.append({"id": lead_id, "reason": f"Status is {lead.status}."})
        elif not lead.first_message.strip():
            excluded.append({"id": lead_id, "reason": "No first message written."})
        elif not normalize_phone(lead.phone_whatsapp):
            excluded.append({"id": lead_id, "reason": "No WhatsApp number."})
        else:
            sendable_ids.append(lead_id)
    if not sendable_ids:
        return Response(
            {"detail": "None of the selected leads can be sent.", "excluded": excluded},
            status=status.HTTP_400_BAD_REQUEST,
        )
    capped = sendable_ids[: stats["remaining_today"]]
    job = LeadBulkSendJob.objects.create(
        lead_ids=capped,
        daily_limit=settings_obj.daily_limit,
        min_delay_seconds=settings_obj.min_delay_seconds,
        max_delay_seconds=settings_obj.max_delay_seconds,
        created_by=request.user,
    )
    Lead.objects.filter(pk__in=capped).update(status=Lead.Status.QUEUED)
    _start_job_thread(job.id)
    return Response(
        {
            "job": serialize_job(job),
            "queued": len(capped),
            "excluded": excluded,
            "over_daily_limit": len(sendable_ids) - len(capped),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_bulk_job_view(request, job_id):
    try:
        job = LeadBulkSendJob.objects.get(pk=job_id)
    except LeadBulkSendJob.DoesNotExist:
        return Response({"detail": "Bulk send job not found."}, status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response({"job": serialize_job(job)})

    action = str(request.data.get("action") or "").strip().lower()
    if action == "pause" and job.status == LeadBulkSendJob.JobStatus.RUNNING:
        job.status = LeadBulkSendJob.JobStatus.PAUSED
        job.save(update_fields=["status", "updated_at"])
    elif action == "stop" and job.status in {
        LeadBulkSendJob.JobStatus.RUNNING, LeadBulkSendJob.JobStatus.PAUSED
    }:
        job.status = LeadBulkSendJob.JobStatus.STOPPED
        job.save(update_fields=["status", "updated_at"])
        remaining_ids = (job.lead_ids or [])[job.current_index :]
        Lead.objects.filter(pk__in=remaining_ids, status=Lead.Status.QUEUED).update(
            status=Lead.Status.NEW
        )
    elif action == "resume" and job.status == LeadBulkSendJob.JobStatus.PAUSED:
        if not waha_configured():
            return Response(
                {"detail": "WAHA is not configured yet. Fill the connection settings in WhatsApp Leads."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        job.status = LeadBulkSendJob.JobStatus.RUNNING
        job.last_error = ""
        job.save(update_fields=["status", "last_error", "updated_at"])
        _start_job_thread(job.id)
    else:
        return Response(
            {"detail": f"Cannot {action or 'change'} a job that is {job.status}."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    job.refresh_from_db()
    return Response({"job": serialize_job(job)})


def serialize_draft(draft: LeadReplyDraft) -> dict:
    return {
        "id": draft.id,
        "lead_id": draft.lead_id,
        "kind": draft.kind,
        "incoming_message": draft.incoming_message,
        "draft_text": draft.draft_text,
        "language": draft.language,
        "tone": draft.tone,
        "suggested_status": draft.suggested_status,
        "status": draft.status,
        "created_by": draft.created_by.email if draft.created_by else None,
        "reviewed_by": draft.reviewed_by.email if draft.reviewed_by else None,
        "reviewed_at": draft.reviewed_at.isoformat() if draft.reviewed_at else None,
        "sent_at": draft.sent_at.isoformat() if draft.sent_at else None,
        "created_at": draft.created_at.isoformat(),
    }


@api_view(["GET"])
@permission_classes([IsSuperUser])
def admin_lead_alerts_view(request):
    return Response(_lead_alerts())


@api_view(["GET"])
@permission_classes([IsSuperUser])
def admin_lead_reply_media_view(request, event_id):
    """Authenticated proxy for WAHA media. API key never reaches browser."""
    import urllib.request, urllib.error
    from urllib.parse import urlparse
    event = LeadWebhookEvent.objects.select_related("lead").filter(pk=event_id, event_type="message").first()
    if not event or not event.lead_id or not event.lead.system_sent_at:
        return Response({"detail": "Media not found."}, status=404)
    content = extract_message_content((event.payload or {}).get("payload") or {})
    media_url = content.get("media_url") or ""
    if not media_url:
        return Response({"detail": "This WhatsApp media is no longer available. Open WhatsApp to view it."}, status=404)
    cfg = waha_config(); base = cfg["base_url"].rstrip("/")
    parsed = urlparse(media_url); base_parsed = urlparse(base)
    # WAHA may report localhost/internal host; rewrite to configured public WAHA host, keep path only.
    path = parsed.path + (("?" + parsed.query) if parsed.query else "")
    if not path.startswith("/api/files/") and "/files/" not in path:
        return Response({"detail": "Unsupported media location."}, status=400)
    req = urllib.request.Request(base + path, headers={"X-Api-Key": cfg["api_key"]} if cfg["api_key"] else {})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read(50*1024*1024)
            ctype = resp.headers.get("Content-Type") or content.get("media_mimetype") or "application/octet-stream"
    except Exception:
        return Response({"detail": "This WhatsApp media has expired or WAHA could not provide it. Open WhatsApp to view it."}, status=404)
    filename = content.get("media_filename") or f"whatsapp-{event.id}"
    response = HttpResponse(data, content_type=ctype)
    response["Content-Disposition"] = f'inline; filename="{filename}"'
    response["Cache-Control"] = "private, max-age=3600"
    return response


@api_view(["POST"])
@permission_classes([IsSuperUser])
def admin_lead_reply_read_view(request, event_id):
    """Mark one replies-inbox message as read. Admin only, no WAHA call."""
    event = _incoming_reply_events().filter(pk=event_id).first()
    if event is None:
        return Response({"detail": "Reply not found."}, status=status.HTTP_404_NOT_FOUND)
    if event.read_at is None:
        event.read_at = timezone.now()
        event.save(update_fields=["read_at"])
    return Response({
        "ok": True,
        "id": event.id,
        "read_at": event.read_at.isoformat(),
        "replies_unread_count": _incoming_reply_events().filter(read_at__isnull=True).count(),
    })


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_replies_read_all_view(request):
    """Mark every replies-inbox message as read. Admin only, no WAHA call."""
    unread_ids = list(
        _incoming_reply_events().filter(read_at__isnull=True).values_list("id", flat=True)
    )
    marked = LeadWebhookEvent.objects.filter(pk__in=unread_ids).update(read_at=timezone.now())
    return Response({"ok": True, "marked_read": marked, "replies_unread_count": 0})


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_generate_sequence_view(request, pk):
    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return Response({"detail": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)
    # Preview only: the admin reviews/edits, then saves. Nothing is stored
    # or sent by this endpoint.
    _apply_lead_fields(lead, request.data)
    return Response(default_followup_sequence(lead))


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_followup_view(request, pk):
    """Send (via WAHA) or manually mark the next due follow-up. Stops
    permanently on opted_out / replied / won / lost."""
    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return Response({"detail": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)
    if lead.status == Lead.Status.OPTED_OUT:
        return Response(
            {"detail": "This lead opted out. Follow-ups are stopped."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if not lead.system_sent_at:
        return Response(
            {"detail": "Follow-ups only go to leads messaged through this system."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if lead.status not in FOLLOWUP_ACTIVE_STATUSES:
        return Response(
            {"detail": f"No follow-up is active while status is {lead.status}."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if lead.followup_step >= len(FOLLOWUP_OFFSETS_DAYS):
        return Response(
            {"detail": "All follow-ups (day 2, 5 and 10) are already done."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    action = str(request.data.get("action") or "send").strip().lower()
    message = getattr(lead, FOLLOWUP_FIELDS[lead.followup_step]).strip()
    if not message:
        return Response(
            {"detail": "Write the follow-up message before sending."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    day = FOLLOWUP_OFFSETS_DAYS[lead.followup_step]
    if action == "mark_sent":
        lead.followup_step += 1
        lead.save(update_fields=["followup_step", "updated_at"])
        LeadSendLog.objects.create(
            lead=lead, user=request.user, channel="manual",
            result=LeadSendLog.Result.MANUAL_SENT,
            detail=f"Day {day} follow-up marked sent manually.",
            message_preview=message[:500],
        )
        lead.refresh_from_db()
        return Response({"ok": True, "detail": f"Day {day} follow-up marked sent.", "lead": serialize_lead(lead)})
    # AI writes the follow-up from the prior system message and no-reply
    # context. It enters the approval queue; it is not sent here.
    kind = f"followup_day{day}"
    existing = LeadAIMessage.objects.filter(
        lead=lead, kind=kind,
        status__in=[LeadAIMessage.QueueStatus.PENDING, LeadAIMessage.QueueStatus.APPROVED],
    ).first()
    ai_message = existing or generate_ai_message(lead, kind, user=request.user)
    return Response(
        {
            "ok": True,
            "detail": f"Day {day} follow-up written and waiting in the AI approval queue.",
            "ai_message": serialize_ai_message(ai_message),
            "queue": _ai_queue(), "ai": ai_summary(),
        },
        status=status.HTTP_201_CREATED,
    )

@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_log_reply_view(request, pk):
    """Manually log a reply the admin received (e.g. on their own WhatsApp).
    Updates status suggestion, stops follow-ups, and creates a pending
    reply draft for human approval. Never auto-sends."""
    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return Response({"detail": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)
    incoming = str(request.data.get("incoming_message") or "").strip()
    if not incoming:
        return Response(
            {"detail": "Paste the reply you received."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    suggested = suggest_status(incoming)
    apply_status = str(request.data.get("apply_status") or "").lower() in {"1", "true", "yes"}
    if apply_status:
        lead.status = suggested
        lead.save(update_fields=["status", "updated_at"])
    kind = detect_objection(incoming)
    ai_message = generate_ai_message(lead, "reply", user=request.user, incoming=incoming)
    draft = LeadReplyDraft.objects.create(
        lead=lead, kind=kind, incoming_message=incoming,
        draft_text=ai_message.output,
        language=lead.language or ("Roman Urdu" if (lead.country or "").lower() == "pakistan" else "English"),
        suggested_status=suggested, created_by=request.user,
    )
    LeadSendLog.objects.create(
        lead=lead, user=request.user, channel="manual",
        result=LeadSendLog.Result.SKIPPED,
        detail=f"Reply logged manually. Suggested status: {suggested}. Draft #{draft.id} pending approval.",
        message_preview=incoming[:500],
    )
    lead.refresh_from_db()
    return Response(
        {
            "lead": serialize_lead(lead),
            "draft": serialize_draft(draft),
            "suggested_status": suggested,
            "status_applied": apply_status,
            "ai_message": serialize_ai_message(ai_message),
            "ai": ai_summary(),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_reply_draft_view(request, pk):
    """Create a reply/objection/qualify draft for approval. Never sends."""
    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return Response({"detail": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)
    incoming = str(request.data.get("incoming_message") or "").strip()
    kind = str(request.data.get("kind") or "").strip().lower() or detect_objection(incoming)
    valid_kinds = {choice.value for choice in LeadReplyDraft.Kind}
    if kind not in valid_kinds:
        kind = "reply"
    generated = generate_reply_draft(lead, incoming, kind)
    supplied = str(request.data.get("draft_text") or "").strip()
    ai_message = None if supplied else generate_ai_message(lead, "reply", user=request.user, incoming=incoming)
    draft_text = supplied or ai_message.output
    draft = LeadReplyDraft.objects.create(
        lead=lead, kind=kind, incoming_message=incoming, draft_text=draft_text,
        language=lead.language or ("Roman Urdu" if (lead.country or "").lower() == "pakistan" else "English"),
        tone=str(request.data.get("tone") or "friendly").strip() or "friendly",
        suggested_status=generated["suggested_status"], created_by=request.user,
    )
    return Response(
        {"draft": serialize_draft(draft),
         "ai_message": serialize_ai_message(ai_message) if ai_message else None,
         "ai": ai_summary()},
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "POST"])
@permission_classes([IsSuperUser])
@parser_classes([JSONParser, FormParser])
def admin_lead_draft_detail_view(request, draft_id):
    try:
        draft = LeadReplyDraft.objects.select_related("lead").get(pk=draft_id)
    except LeadReplyDraft.DoesNotExist:
        return Response({"detail": "Draft not found."}, status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response({"draft": serialize_draft(draft)})
    if request.method == "PATCH":
        if draft.status == LeadReplyDraft.DraftStatus.SENT:
            return Response(
                {"detail": "A sent draft cannot be edited."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if "draft_text" in request.data:
            draft.draft_text = str(request.data.get("draft_text") or "").strip()
        draft.save(update_fields=["draft_text", "updated_at"])
        return Response({"draft": serialize_draft(draft)})

    action = str(request.data.get("action") or "").strip().lower()
    if action == "regenerate":
        if draft.status == LeadReplyDraft.DraftStatus.SENT:
            return Response({"detail": "A sent draft cannot be regenerated."}, status=status.HTTP_400_BAD_REQUEST)
        incoming = draft.incoming_message or draft.lead.last_reply_message
        generated = generate_reply_draft(draft.lead, incoming, draft.kind)
        ai_message = generate_ai_message(draft.lead, "reply", user=request.user, incoming=incoming)
        draft.status = LeadReplyDraft.DraftStatus.REJECTED
        draft.reviewed_by = request.user
        draft.reviewed_at = timezone.now()
        draft.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
        fresh = LeadReplyDraft.objects.create(
            lead=draft.lead, kind=draft.kind, incoming_message=incoming,
            draft_text=ai_message.output, language=draft.language, tone=draft.tone,
            suggested_status=generated["suggested_status"], created_by=request.user,
        )
        return Response({"draft": serialize_draft(fresh), "ai_message": serialize_ai_message(ai_message), "ai": ai_summary()})
    if action == "approve":
        if draft.status not in {
            LeadReplyDraft.DraftStatus.PENDING, LeadReplyDraft.DraftStatus.REJECTED
        }:
            return Response(
                {"detail": f"Cannot approve a draft that is {draft.status}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        draft.status = LeadReplyDraft.DraftStatus.APPROVED
        draft.reviewed_by = request.user
        draft.reviewed_at = timezone.now()
        draft.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
        # Approving can also apply the suggested lead status, only if asked.
        if str(request.data.get("apply_suggested_status") or "").lower() in {"1", "true", "yes"}:
            if draft.suggested_status:
                draft.lead.status = draft.suggested_status
                draft.lead.save(update_fields=["status", "updated_at"])
        return Response({"draft": serialize_draft(draft)})
    if action == "reject":
        if draft.status == LeadReplyDraft.DraftStatus.SENT:
            return Response(
                {"detail": "A sent draft cannot be rejected."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        draft.status = LeadReplyDraft.DraftStatus.REJECTED
        draft.reviewed_by = request.user
        draft.reviewed_at = timezone.now()
        draft.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
        return Response({"draft": serialize_draft(draft)})
    if action == "send":
        # Human approval gate: only an approved draft can be sent, and only
        # by this explicit action. Replies are never auto-sent.
        if draft.status != LeadReplyDraft.DraftStatus.APPROVED:
            return Response(
                {"detail": "Approve the draft first. Replies are never auto-sent."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        lead = draft.lead
        if lead.status == Lead.Status.OPTED_OUT and draft.suggested_status != Lead.Status.OPTED_OUT:
            return Response(
                {"detail": "This lead opted out and will not be messaged."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not waha_configured():
            return Response(
                {"detail": "WAHA is not configured yet. Fill the connection settings in WhatsApp Leads."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        try:
            waha_send_text(lead.phone_whatsapp, draft.draft_text)
        except WahaError as exc:
            LeadSendLog.objects.create(
                lead=lead, user=request.user, channel="waha",
                result=LeadSendLog.Result.FAILED,
                detail=f"Reply draft #{draft.id} send failed: {exc}",
                message_preview=draft.draft_text[:500],
            )
            return Response({"ok": False, "detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        draft.status = LeadReplyDraft.DraftStatus.SENT
        draft.sent_at = timezone.now()
        draft.save(update_fields=["status", "sent_at", "updated_at"])
        lead.last_outbound_message = draft.draft_text
        lead.save(update_fields=["last_outbound_message", "updated_at"])
        LeadAIMessage.objects.filter(
            lead=lead, kind="reply", output=draft.draft_text,
            status__in=[LeadAIMessage.QueueStatus.PENDING, LeadAIMessage.QueueStatus.APPROVED],
        ).update(status=LeadAIMessage.QueueStatus.SENT, sent_at=timezone.now())
        LeadSendLog.objects.create(
            lead=lead, user=request.user, channel="waha",
            result=LeadSendLog.Result.SENT,
            detail=f"Approved reply draft #{draft.id} sent via WAHA.",
            message_preview=draft.draft_text[:500],
        )
        return Response({"ok": True, "draft": serialize_draft(draft)})
    return Response(
        {"detail": "Action must be approve, reject, regenerate or send."},
        status=status.HTTP_400_BAD_REQUEST,
    )

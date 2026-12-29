"""Admin API for WhatsApp client-hunting leads.

Everything here is superuser-only. Sending goes through WAHA (unofficial
WhatsApp Web gateway) via core.waha; nothing is ever sent automatically
on import. Bulk sends run in a background thread with human delays, a
daily limit, and a pause/stop flag checked between sends.
"""

import csv
import io
import random
import threading
import time
from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.db import IntegrityError, close_old_connections
from django.db.models import Count, Q
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from core.models import Lead, LeadBulkSendJob, LeadSendLog, LeadSettings, normalize_phone
from core.permissions import IsSuperUser
from core.waha import WahaError, waha_configured, waha_send_text, waha_status

LEAD_FIELDS = [
    "business_name", "country", "city", "niche", "website", "phone_whatsapp",
    "email", "problem", "service_angle", "first_message", "priority",
    "source_url", "status", "notes", "campaign",
]
EXPORT_FIELDS = [
    "id", "business_name", "country", "city", "niche", "website",
    "phone_whatsapp", "email", "rating", "reviews", "problem",
    "service_angle", "first_message", "priority", "source_url", "status",
    "notes", "campaign", "sent_at", "last_error", "created_at", "updated_at",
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
        "sent_at": lead.sent_at.isoformat() if lead.sent_at else None,
        "last_error": lead.last_error,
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


def _filtered_leads(params):
    qs = Lead.objects.all()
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
    ]:
        value = (params.get(param) or "").strip()
        if value:
            qs = qs.filter(**{f"{field}__iexact": value})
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
    return {
        "total": Lead.objects.count(),
        "by_status": {choice.value: by_status.get(choice.value, 0) for choice in Lead.Status},
        "sent_today": sent_today,
        "daily_limit": settings_obj.daily_limit,
        "remaining_today": max(0, settings_obj.daily_limit - sent_today),
    }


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

    return Response(
        {
            "preview": preview,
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
        rows.append({field: data.get(field) or "" for field in EXPORT_FIELDS})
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
        except (TypeError, ValueError):
            return Response(
                {"detail": "Settings values must be numbers."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if settings_obj.max_delay_seconds < settings_obj.min_delay_seconds:
            settings_obj.max_delay_seconds = settings_obj.min_delay_seconds
        settings_obj.save()
    stats = _lead_stats()
    return Response(
        {
            "daily_limit": settings_obj.daily_limit,
            "min_delay_seconds": settings_obj.min_delay_seconds,
            "max_delay_seconds": settings_obj.max_delay_seconds,
            "sent_today": stats["sent_today"],
            "remaining_today": stats["remaining_today"],
        }
    )


@api_view(["GET"])
@permission_classes([IsSuperUser])
def admin_waha_status_view(request):
    return Response(waha_status())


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
    lead.last_error = ""
    lead.save(update_fields=["status", "sent_at", "last_error", "updated_at"])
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
            {"detail": "WAHA is not configured on the backend yet (WAHA_BASE_URL, WAHA_API_KEY, WAHA_SESSION)."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    ok, detail = _send_one_lead(lead, request.user)
    lead.refresh_from_db()
    return Response(
        {"ok": ok, "detail": detail, "lead": serialize_lead(lead)},
        status=status.HTTP_200_OK if ok else status.HTTP_502_BAD_GATEWAY,
    )


def serialize_job(job: LeadBulkSendJob) -> dict:
    return {
        "id": job.id,
        "status": job.status,
        "total": len(job.lead_ids or []),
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
            if lead is None or lead.status not in SENDABLE_STATUSES:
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
            {"detail": "WAHA is not configured on the backend yet (WAHA_BASE_URL, WAHA_API_KEY, WAHA_SESSION)."},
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
                {"detail": "WAHA is not configured on the backend yet."},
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

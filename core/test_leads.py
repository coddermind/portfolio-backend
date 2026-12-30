import io
import os
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from core.lead_views import _run_bulk_job
from core.models import Lead, LeadBulkSendJob, LeadImportBatch, LeadSendLog, LeadSettings, User
from core.waha import WahaError

CSV_SAMPLE = (
    "business_name,country,city,niche,phone_whatsapp,first_message,priority,campaign\n"
    "Test Salon One,Pakistan,Faisalabad,Salon,+92 300 1111111,Hello one,A,test-batch\n"
    "Test Salon Two,Pakistan,Lahore,Salon,+92 300 2222222,Hello two,B,test-batch\n"
    "Test Salon One,Pakistan,Faisalabad,Salon,+923001111111,Duplicate row,A,test-batch\n"
    ",Pakistan,Lahore,Salon,+92 300 3333333,No name,B,test-batch\n"
)


class LeadAdminApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            email="admin@example.com", password="test-pass-123"
        )
        self.client.force_authenticate(user=self.admin)

    def make_lead(self, **kwargs):
        defaults = {
            "business_name": "Glow Salon",
            "country": "Pakistan",
            "city": "Faisalabad",
            "niche": "Salon",
            "phone_whatsapp": "+92 300 1234567",
            "first_message": "Assalam o Alaikum, ...",
            "campaign": "june-salons",
        }
        defaults.update(kwargs)
        return Lead.objects.create(**defaults)

    def test_unauthenticated_is_rejected(self):
        anon = APIClient()
        for url in [
            "/api/admin/leads/",
            "/api/admin/leads/export/",
            "/api/admin/leads/settings/",
            "/api/admin/leads/waha/status/",
            "/api/admin/leads/bulk-send/",
        ]:
            response = anon.get(url)
            self.assertIn(response.status_code, (401, 403), url)

    def test_create_list_filter_and_duplicate_check(self):
        response = self.client.post(
            "/api/admin/leads/",
            {"business_name": "Glow Salon", "phone_whatsapp": "+92 300 1234567",
             "country": "Pakistan", "niche": "Salon", "first_message": "Hi"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        duplicate = self.client.post(
            "/api/admin/leads/",
            {"business_name": "glow salon", "phone_whatsapp": "+923001234567"},
            format="json",
        )
        self.assertEqual(duplicate.status_code, 409)

        self.make_lead(business_name="Other Clinic", phone_whatsapp="+92 321 9999999",
                       niche="Clinic", country="UAE")
        listing = self.client.get("/api/admin/leads/?niche=Salon")
        self.assertEqual(listing.data["count"], 1)
        self.assertEqual(listing.data["stats"]["total"], 2)
        self.assertIn("Pakistan", listing.data["facets"]["countries"])
        search = self.client.get("/api/admin/leads/?q=clinic")
        self.assertEqual(search.data["count"], 1)

    def test_csv_import_preview_then_import_skips_duplicates(self):
        upload = SimpleUploadedFile("leads.csv", CSV_SAMPLE.encode(), content_type="text/csv")
        preview = self.client.post(
            "/api/admin/leads/import/", {"file": upload, "preview": "true"}, format="multipart"
        )
        self.assertEqual(preview.status_code, 200)
        self.assertEqual(preview.data["would_create"], 2)
        self.assertEqual(preview.data["duplicates_skipped"], 1)
        self.assertEqual(preview.data["invalid_rows"], 1)
        self.assertEqual(Lead.objects.count(), 0)

        upload = SimpleUploadedFile("leads.csv", CSV_SAMPLE.encode(), content_type="text/csv")
        result = self.client.post(
            "/api/admin/leads/import/", {"file": upload}, format="multipart"
        )
        self.assertEqual(result.data["created"], 2)
        self.assertEqual(Lead.objects.count(), 2)
        lead = Lead.objects.get(business_name="Test Salon One")
        self.assertEqual(lead.priority, Lead.Priority.HIGH)
        self.assertEqual(lead.status, Lead.Status.NEW)
        self.assertEqual(lead.campaign, "test-batch")

    def test_import_batch_date_saved_and_date_filter_export(self):
        from datetime import datetime
        from zoneinfo import ZoneInfo
        upload = SimpleUploadedFile("dec-leads.csv", CSV_SAMPLE.encode(), content_type="text/csv")
        result = self.client.post("/api/admin/leads/import/", {"file": upload}, format="multipart")
        self.assertEqual(result.data["created"], 2)
        batch = LeadImportBatch.objects.get()
        self.assertEqual(batch.filename, "dec-leads.csv")
        self.assertEqual(batch.created_count, 2)
        self.assertEqual(result.data["import_batch"]["id"], batch.id)
        lead = Lead.objects.get(business_name="Test Salon One")
        self.assertEqual(lead.import_batch_id, batch.id)
        self.assertEqual(lead.imported_at, batch.imported_at)
        self.assertFalse(lead.imported_at_is_estimated)
        # Move batch to 29 Dec 2026 Pakistan time, add a legacy lead created then.
        imported = datetime(2026, 12, 29, 10, 0, tzinfo=ZoneInfo("Asia/Karachi"))
        LeadImportBatch.objects.filter(pk=batch.pk).update(imported_at=imported)
        Lead.objects.filter(import_batch=batch).update(imported_at=imported)
        legacy = self.make_lead(business_name="Legacy Clinic", phone_whatsapp="+92 321 5555555", niche="Clinic")
        Lead.objects.filter(pk=legacy.pk).update(created_at=imported, imported_at=imported, imported_at_is_estimated=True)
        listing = self.client.get("/api/admin/leads/?imported_from=2026-12-29&imported_to=2026-12-29&niche=Salon")
        self.assertEqual(listing.data["count"], 2)
        self.assertEqual(listing.data["results"][0]["import_batch_filename"], "dec-leads.csv")
        self.assertEqual(listing.data["facets"]["import_batches"][0]["id"], batch.id)
        other_day = self.client.get("/api/admin/leads/?imported_from=2026-12-30&imported_to=2026-12-30")
        self.assertEqual(other_day.data["count"], 0)
        export = self.client.get("/api/admin/leads/export/?imported_from=2026-12-29&imported_to=2026-12-29&niche=Clinic")
        body = export.content.decode()
        self.assertIn("Legacy Clinic", body)
        self.assertIn("imported_at", body)
        self.assertNotIn("Test Salon One", body)

    def test_xlsx_import_and_export(self):
        from openpyxl import Workbook, load_workbook

        workbook = Workbook()
        sheet = workbook.active
        sheet.append(["Business", "WhatsApp", "Message", "Campaign"])
        sheet.append(["Excel Salon", "+92 333 4444444", "Hello excel", "excel-batch"])
        buffer = io.BytesIO()
        workbook.save(buffer)
        upload = SimpleUploadedFile(
            "leads.xlsx", buffer.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        result = self.client.post(
            "/api/admin/leads/import/", {"file": upload}, format="multipart"
        )
        self.assertEqual(result.data["created"], 1)

        csv_export = self.client.get("/api/admin/leads/export/?export_format=csv")
        self.assertEqual(csv_export.status_code, 200)
        self.assertIn("Excel Salon", csv_export.content.decode())

        xlsx_export = self.client.get("/api/admin/leads/export/?export_format=xlsx")
        self.assertEqual(xlsx_export.status_code, 200)
        exported = load_workbook(io.BytesIO(xlsx_export.content), read_only=True)
        rows = list(exported.active.iter_rows(values_only=True))
        self.assertEqual(rows[0][1], "business_name")
        self.assertEqual(rows[1][1], "Excel Salon")

    def test_mark_sent_manually_writes_audit_log(self):
        lead = self.make_lead()
        response = self.client.patch(
            f"/api/admin/leads/{lead.id}/", {"status": "sent"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        lead.refresh_from_db()
        self.assertIsNotNone(lead.sent_at)
        log = LeadSendLog.objects.get(lead=lead)
        self.assertEqual(log.result, LeadSendLog.Result.MANUAL_SENT)
        self.assertEqual(log.user, self.admin)

        response = self.client.patch(
            f"/api/admin/leads/{lead.id}/", {"status": "new"}, format="json"
        )
        lead.refresh_from_db()
        self.assertIsNone(lead.sent_at)

    def test_waha_status_not_configured_is_graceful(self):
        with patch.dict(os.environ, {"WAHA_BASE_URL": ""}, clear=False):
            response = self.client.get("/api/admin/leads/waha/status/")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["configured"])
        self.assertEqual(response.data["status"], "not_configured")

    def test_single_send_success_failure_and_opt_out(self):
        lead = self.make_lead()
        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}), patch(
            "core.lead_views.waha_send_text", return_value={"id": "msg1"}
        ) as send:
            response = self.client.post(f"/api/admin/leads/{lead.id}/send/", {}, format="json")
        self.assertEqual(response.status_code, 200)
        send.assert_called_once()
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.SENT)
        self.assertIsNotNone(lead.sent_at)

        # Resend without force is blocked.
        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}):
            response = self.client.post(f"/api/admin/leads/{lead.id}/send/", {}, format="json")
        self.assertEqual(response.status_code, 409)

        failing = self.make_lead(business_name="Fail Salon", phone_whatsapp="+92 300 5555555")
        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}), patch(
            "core.lead_views.waha_send_text", side_effect=WahaError("session not working")
        ):
            response = self.client.post(f"/api/admin/leads/{failing.id}/send/", {}, format="json")
        self.assertEqual(response.status_code, 502)
        failing.refresh_from_db()
        self.assertEqual(failing.status, Lead.Status.FAILED)
        self.assertIn("session not working", failing.last_error)

        opted_out = self.make_lead(
            business_name="Opted Out Salon", phone_whatsapp="+92 300 6666666",
            status=Lead.Status.OPTED_OUT,
        )
        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}), patch(
            "core.lead_views.waha_send_text"
        ) as send:
            response = self.client.post(
                f"/api/admin/leads/{opted_out.id}/send/", {}, format="json"
            )
        self.assertEqual(response.status_code, 400)
        send.assert_not_called()

    def test_bulk_send_excludes_opted_out_and_respects_daily_limit(self):
        settings_obj = LeadSettings.load()
        settings_obj.daily_limit = 2
        settings_obj.min_delay_seconds = 5
        settings_obj.max_delay_seconds = 5
        settings_obj.save()
        leads = [
            self.make_lead(business_name=f"Bulk Salon {i}", phone_whatsapp=f"+92 300 777000{i}")
            for i in range(3)
        ]
        opted_out = self.make_lead(
            business_name="Bulk Opted Out", phone_whatsapp="+92 300 7779999",
            status=Lead.Status.OPTED_OUT,
        )
        ids = [lead.id for lead in leads] + [opted_out.id]

        no_confirm = self.client.post(
            "/api/admin/leads/bulk-send/", {"lead_ids": ids}, format="json"
        )
        self.assertEqual(no_confirm.status_code, 400)

        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}), patch(
            "core.lead_views._start_job_thread"
        ):
            response = self.client.post(
                "/api/admin/leads/bulk-send/",
                {"lead_ids": ids, "confirm": True},
                format="json",
            )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["queued"], 2)  # daily limit caps the job
        self.assertEqual(response.data["over_daily_limit"], 1)
        self.assertEqual(len(response.data["excluded"]), 1)

        job = LeadBulkSendJob.objects.get(pk=response.data["job"]["id"])
        with patch("core.lead_views.waha_send_text", return_value={"id": "m"}), patch(
            "core.lead_views.time.sleep", return_value=None
        ):
            _run_bulk_job(job.id)
        job.refresh_from_db()
        self.assertEqual(job.status, LeadBulkSendJob.JobStatus.COMPLETED)
        self.assertEqual(job.sent_count, 2)
        self.assertEqual(
            Lead.objects.filter(status=Lead.Status.SENT).count(), 2
        )
        opted_out.refresh_from_db()
        self.assertEqual(opted_out.status, Lead.Status.OPTED_OUT)

    def test_bulk_job_pause_and_stop_controls(self):
        lead = self.make_lead(status=Lead.Status.QUEUED)
        job = LeadBulkSendJob.objects.create(
            lead_ids=[lead.id], created_by=self.admin
        )
        response = self.client.post(
            f"/api/admin/leads/bulk-send/{job.id}/", {"action": "pause"}, format="json"
        )
        self.assertEqual(response.data["job"]["status"], "paused")
        response = self.client.post(
            f"/api/admin/leads/bulk-send/{job.id}/", {"action": "stop"}, format="json"
        )
        self.assertEqual(response.data["job"]["status"], "stopped")
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.NEW)

    def test_settings_update(self):
        response = self.client.patch(
            "/api/admin/leads/settings/",
            {"daily_limit": 15, "min_delay_seconds": 60, "max_delay_seconds": 90},
            format="json",
        )
        self.assertEqual(response.data["daily_limit"], 15)
        self.assertEqual(response.data["remaining_today"], 15)

    def test_waha_dashboard_settings_encrypted_and_masked(self):
        # Saving settings must not touch WAHA; summary live-check is mocked.
        with patch("core.lead_views.configure_waha_webhook") as configure, patch(
            "core.waha._request_json", side_effect=WahaError("unreachable in test")
        ):
            response = self.client.patch("/api/admin/leads/settings/", {"waha_base_url":"https://waha.example.com/","waha_session":"sales","waha_api_key":"secret-key-123"}, format="json")
        configure.assert_not_called()
        self.assertEqual(response.data["waha_base_url"], "https://waha.example.com")
        self.assertTrue(response.data["waha_api_key_set"])
        self.assertNotIn("secret-key-123", str(response.data))
        saved = LeadSettings.load()
        self.assertNotIn("secret-key-123", saved.waha_api_key_encrypted)
        self.assertEqual(saved.get_waha_api_key(), "secret-key-123")


class LeadCategorizationFollowupDraftTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            email="admin2@example.com", password="test-pass-123"
        )
        self.client.force_authenticate(user=self.admin)

    def make_lead(self, **kwargs):
        defaults = {
            "business_name": "City Dental",
            "country": "Pakistan",
            "city": "Lahore",
            "niche": "Clinic",
            "phone_whatsapp": "+92 321 1234567",
            "first_message": "Assalam o Alaikum...",
            "campaign": "clinics",
        }
        defaults.update(kwargs)
        return Lead.objects.create(**defaults)

    def test_categories_filters_and_stats_breakdown(self):
        self.make_lead(
            service_needed="booking", service_tags=["whatsapp_automation", "website"],
            pay_potential="high", pay_potential_reason="Busy clinic, 400 reviews",
            language="Roman Urdu", preferred_channel="whatsapp",
        )
        self.make_lead(
            business_name="Dubai Store", phone_whatsapp="+971 50 1234567",
            country="UAE", service_needed="online_store", pay_potential="medium",
            language="English", preferred_channel="email",
        )
        by_service = self.client.get("/api/admin/leads/?service_needed=booking")
        self.assertEqual(by_service.data["count"], 1)
        self.assertEqual(by_service.data["results"][0]["service_tags"][0], "whatsapp_automation")
        by_pay = self.client.get("/api/admin/leads/?pay_potential=high")
        self.assertEqual(by_pay.data["count"], 1)
        listing = self.client.get("/api/admin/leads/")
        self.assertEqual(listing.data["stats"]["by_service"]["booking"], 1)
        self.assertEqual(listing.data["stats"]["by_service"]["online_store"], 1)
        self.assertEqual(listing.data["stats"]["by_country"]["Pakistan"], 1)
        self.assertEqual(listing.data["stats"]["by_pay_potential"]["high"], 1)
        self.assertIn("alerts", listing.data)

    def test_import_accepts_new_columns_and_export_includes_them(self):
        csv_text = (
            "business_name,phone_whatsapp,first_message,service_needed,service_tags,"
            "pay_potential,pay_potential_reason,language,preferred_channel,country\n"
            "Tax Pros,+92 300 9998888,Hello,tax/accountancy team,website,high,"
            "Growing firm,Roman Urdu,whatsapp,Pakistan\n"
        )
        upload = SimpleUploadedFile("leads.csv", csv_text.encode(), content_type="text/csv")
        result = self.client.post("/api/admin/leads/import/", {"file": upload}, format="multipart")
        self.assertEqual(result.data["created"], 1)
        lead = Lead.objects.get(business_name="Tax Pros")
        self.assertEqual(lead.service_needed, "tax_accountancy")
        self.assertEqual(lead.pay_potential, "high")
        self.assertTrue(lead.followup_day2_message)
        self.assertTrue(lead.followup_day10_message)
        export = self.client.get("/api/admin/leads/export/?export_format=csv")
        body = export.content.decode()
        self.assertIn("service_needed", body)
        self.assertIn("tax_accountancy", body)
        self.assertIn("followup_day2_message", body)

    def test_followup_due_from_sent_at_and_mark_sent(self):
        from datetime import timedelta

        from django.utils import timezone

        lead = self.make_lead(
            status=Lead.Status.SENT,
            sent_at=timezone.now() - timedelta(days=3),
            system_sent_at=timezone.now() - timedelta(days=3),
            followup_day2_message="Day 2 hello",
            followup_day5_message="Day 5 hello",
            followup_day10_message="Day 10 hello",
        )
        detail = self.client.get(f"/api/admin/leads/{lead.id}/")
        self.assertTrue(detail.data["followup_due"])
        self.assertEqual(detail.data["next_followup_day"], 2)
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual(alerts.data["followups_due_count"], 1)
        due_filter = self.client.get("/api/admin/leads/?followup_due=1")
        self.assertEqual(due_filter.data["count"], 1)

        marked = self.client.post(
            f"/api/admin/leads/{lead.id}/followup/", {"action": "mark_sent"}, format="json"
        )
        self.assertEqual(marked.status_code, 200)
        lead.refresh_from_db()
        self.assertEqual(lead.followup_step, 1)
        self.assertFalse(marked.data["lead"]["followup_due"])

        # Reply stops the sequence.
        lead.status = Lead.Status.REPLIED
        lead.save()
        blocked = self.client.post(
            f"/api/admin/leads/{lead.id}/followup/", {"action": "mark_sent"}, format="json"
        )
        self.assertEqual(blocked.status_code, 400)

    def test_reply_draft_approval_gate_and_opt_out_suggestion(self):
        lead = self.make_lead(status=Lead.Status.SENT)
        logged = self.client.post(
            f"/api/admin/leads/{lead.id}/log-reply/",
            {"incoming_message": "Price kitna hai? Sample bhej dein", "apply_status": True},
            format="json",
        )
        self.assertEqual(logged.status_code, 201)
        self.assertEqual(logged.data["suggested_status"], "interested")
        draft_id = logged.data["draft"]["id"]
        self.assertEqual(logged.data["draft"]["status"], "pending")
        self.assertIn("Price", logged.data["draft"]["draft_text"])

        # Cannot send before approval.
        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}), patch(
            "core.lead_views.waha_send_text"
        ) as send:
            blocked = self.client.post(
                f"/api/admin/leads/drafts/{draft_id}/", {"action": "send"}, format="json"
            )
        self.assertEqual(blocked.status_code, 400)
        send.assert_not_called()

        approved = self.client.post(
            f"/api/admin/leads/drafts/{draft_id}/", {"action": "approve"}, format="json"
        )
        self.assertEqual(approved.data["draft"]["status"], "approved")
        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}), patch(
            "core.lead_views.waha_send_text", return_value={"id": "m1"}
        ):
            sent = self.client.post(
                f"/api/admin/leads/drafts/{draft_id}/", {"action": "send"}, format="json"
            )
        self.assertEqual(sent.data["draft"]["status"], "sent")

        stop = self.client.post(
            f"/api/admin/leads/{lead.id}/log-reply/",
            {"incoming_message": "Stop, mat bhejo", "apply_status": True},
            format="json",
        )
        self.assertEqual(stop.data["suggested_status"], "opted_out")
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.OPTED_OUT)

    def test_objection_and_qualify_draft_kinds(self):
        lead = self.make_lead(language="English", country="UAE")
        for kind in ["objection_price", "objection_trust", "objection_timing", "qualify"]:
            response = self.client.post(
                f"/api/admin/leads/{lead.id}/reply-draft/",
                {"kind": kind, "incoming_message": "hmm"},
                format="json",
            )
            self.assertEqual(response.status_code, 201, kind)
            self.assertTrue(response.data["draft"]["draft_text"], kind)
        from django.utils import timezone
        Lead.objects.filter(pk=lead.pk).update(system_sent_at=timezone.now())
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual(alerts.data["pending_drafts"], 4)


class WahaWebhookTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(email="webhook@example.com", password="test-pass-123")
        self.client.force_authenticate(user=self.admin)
        from django.utils import timezone
        self.lead = Lead.objects.create(
            business_name="Webhook Salon", country="Pakistan", phone_whatsapp="+92 300 1234567",
            first_message="Hello", status=Lead.Status.SENT, system_sent_at=timezone.now(),
        )
        self.settings_obj = LeadSettings.load()
        self.secret = self.settings_obj.ensure_webhook_secret()

    def signed_post(self, data, secret=None):
        import hashlib, hmac, json
        raw = json.dumps(data, separators=(",", ":")).encode()
        signature = hmac.new((secret or self.secret).encode(), raw, hashlib.sha512).hexdigest()
        return APIClient().post(
            "/api/webhooks/waha/", data=raw, content_type="application/json",
            HTTP_X_WEBHOOK_HMAC=signature, HTTP_X_WEBHOOK_HMAC_ALGORITHM="sha512",
        )

    def test_secret_encrypted_and_bad_signature_rejected(self):
        self.assertNotIn(self.secret, self.settings_obj.webhook_secret_encrypted)
        response = self.signed_post(
            {"id": "evt_bad", "event": "message", "session": "default", "payload": {"from": "923001234567@c.us", "body": "Hi"}},
            secret="wrong",
        )
        self.assertEqual(response.status_code, 401)
        self.settings_obj.refresh_from_db()
        self.assertEqual(self.settings_obj.webhook_last_error, "")
        self.assertIn("invalid HMAC", self.settings_obj.webhook_last_rejected_reason)
        valid = self.signed_post({"id": "evt_after_bad", "event": "session.status", "session": "default", "payload": {"status": "WORKING"}})
        self.assertEqual(valid.status_code, 200)
        self.settings_obj.refresh_from_db()
        self.assertEqual(self.settings_obj.webhook_last_rejected_reason, "")
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, Lead.Status.SENT)

    def test_incoming_reply_matches_lead_stops_followup_and_drafts(self):
        with patch("core.waha_webhook.threading.Thread") as thread:
            response = self.signed_post({
                "id": "evt_reply_1", "event": "message", "session": "default",
                "payload": {"id": "msg1", "from": "923001234567@c.us", "body": "Price kitna hai? Details bhej dein", "fromMe": False},
            })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["lead_id"], self.lead.id)
        thread.assert_called_once()
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, Lead.Status.INTERESTED)
        self.assertEqual(self.lead.last_reply_message, "Price kitna hai? Details bhej dein")
        self.assertIsNotNone(self.lead.last_reply_at)
        self.assertEqual(self.lead.reply_drafts.filter(status="pending").count(), 1)
        self.assertEqual(self.lead.webhook_events.count(), 1)
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual(alerts.data["recent_replies"][0]["lead_id"], self.lead.id)
        self.assertEqual(alerts.data["webhook"]["last_event_type"], "message")
        # Duplicate delivery is idempotent.
        duplicate = self.signed_post({
            "id": "evt_reply_1", "event": "message", "session": "default",
            "payload": {"id": "msg1", "from": "923001234567@c.us", "body": "Price kitna hai? Details bhej dein"},
        })
        self.assertTrue(duplicate.json()["duplicate"])
        self.assertEqual(self.lead.reply_drafts.count(), 1)

    def test_lid_reply_matches_via_remote_jid_alt(self):
        # NOWEB direct chats arrive from @lid; real phone is in _data.key.
        import time
        with patch("core.waha_webhook.threading.Thread"):
            response = self.signed_post({
                "id": "evt_lid_1", "event": "message", "session": "default",
                "payload": {
                    "id": "false_111222333444555@lid_ABC", "timestamp": int(time.time()),
                    "from": "111222333444555@lid", "to": "923065516830@c.us",
                    "body": "Yes please send details", "fromMe": False,
                    "_data": {"key": {
                        "remoteJid": "111222333444555@lid",
                        "remoteJidAlt": "923001234567@s.whatsapp.net",
                        "fromMe": False,
                    }},
                },
            })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["lead_id"], self.lead.id)
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual([i["body"] for i in alerts.data["replies_inbox"]], ["Yes please send details"])
        self.assertEqual(alerts.data["replies_unread_count"], 1)

    def test_unmatched_lid_reply_backfilled_on_alerts(self):
        # Simulate an event stored unmatched by the old extractor.
        import time
        from core.models import LeadWebhookEvent
        LeadWebhookEvent.objects.create(
            event_id="evt_old_unmatched", event_type="message", session="default",
            lead=None, phone_normalized="923065516830", body="Interested, call me",
            payload={"event": "message", "payload": {
                "timestamp": int(time.time()), "from": "111222333444555@lid",
                "to": "923065516830@c.us", "body": "Interested, call me", "fromMe": False,
                "_data": {"key": {"remoteJidAlt": "923001234567@s.whatsapp.net"}},
            }},
            detail="Incoming message stored. No lead matched this phone number.",
        )
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual([i["body"] for i in alerts.data["replies_inbox"]], ["Interested, call me"])
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.last_reply_message, "Interested, call me")

    def test_historical_replay_not_shown_as_reply(self):
        import time
        old = int(time.time()) - 86400 * 30
        with patch("core.waha_webhook.threading.Thread") as thread:
            response = self.signed_post({
                "id": "evt_history_1", "event": "message", "session": "default",
                "payload": {"id": "old1", "timestamp": old, "from": "923001234567@c.us", "body": "old chat", "fromMe": False},
            })
        self.assertEqual(response.status_code, 200)
        thread.assert_not_called()
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual(alerts.data["replies_inbox"], [])
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, Lead.Status.SENT)

    def test_ack_and_session_status_stored(self):
        ack = self.signed_post({"id": "evt_ack", "event": "message.ack", "session": "default", "payload": {"id": "m1", "from": "923001234567@c.us", "ackName": "READ"}})
        self.assertEqual(ack.status_code, 200)
        status_event = self.signed_post({"id": "evt_status", "event": "session.status", "session": "default", "payload": {"name": "default", "status": "WORKING"}})
        self.assertEqual(status_event.status_code, 200)
        self.assertEqual(self.lead.webhook_events.filter(event_type="message.ack", ack="READ").count(), 1)

    def test_dashboard_configure_preserves_config_and_masks_secret(self):
        self.settings_obj.waha_base_url = "https://waha.example.com"
        self.settings_obj.waha_session = "default"
        self.settings_obj.set_waha_api_key("api-key")
        self.settings_obj.save()
        calls = []
        stored = {"config": {"noweb": {"enabled": {"store": True}}, "webhooks": [{"url": "https://other.example/hook", "events": ["message"]}]}}
        def fake_request(method, path, payload=None, timeout=15):
            calls.append((method, path, payload))
            if method == "GET":
                return {"name": "default", "status": "WORKING", "config": stored["config"]}
            stored["config"] = payload["config"]
            return {"name": "default", "status": "STARTING", "config": payload["config"]}
        with patch("core.waha._request_json", side_effect=fake_request):
            response = self.client.post("/api/admin/leads/waha/webhook/", {"action": "repair"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["webhook"]["configured"])
        self.assertNotIn(self.secret, str(response.data))
        put_payload = [call[2] for call in calls if call[0] == "PUT"][-1]
        self.assertEqual(put_payload["config"]["noweb"]["enabled"]["store"], True)
        hooks = put_payload["config"]["webhooks"]
        self.assertEqual(len(hooks), 2)
        ours = [hook for hook in hooks if hook["url"].endswith("/api/webhooks/waha/")][0]
        self.assertEqual(ours["events"], ["message", "message.ack", "session.status"])
        self.assertNotEqual(ours["hmac"]["key"], self.secret)
        self.assertNotIn(ours["hmac"]["key"], str(response.data))

    def _configure_db_webhook_state(self):
        from django.utils import timezone
        self.settings_obj.waha_base_url = "https://waha.example.com"
        self.settings_obj.waha_session = "default"
        self.settings_obj.set_waha_api_key("api-key")
        self.settings_obj.webhook_configured_at = timezone.now()
        self.settings_obj.webhook_last_event_at = timezone.now()
        self.settings_obj.webhook_last_event_type = "session.status"
        self.settings_obj.save()

    def test_webhook_summary_live_missing_webhook_is_not_healthy(self):
        # DB says configured + a (self-test) event arrived, but WAHA has no
        # webhook: summary must report NOT configured, using GET only.
        self._configure_db_webhook_state()
        calls = []
        def fake_request(method, path, payload=None, timeout=15):
            calls.append(method)
            return {"name": "default", "status": "WORKING", "config": {"webhooks": []}}
        with patch("core.waha._request_json", side_effect=fake_request):
            alerts = self.client.get("/api/admin/leads/alerts/")
        webhook = alerts.data["webhook"]
        self.assertTrue(webhook["configured"])
        self.assertFalse(webhook["live_configured"])
        self.assertFalse(webhook["healthy"])
        self.assertIn("NOT configured on WAHA", webhook["health_reason"])
        self.assertEqual(calls, ["GET"])

    def test_webhook_summary_live_correct_webhook_is_healthy(self):
        from core.waha import webhook_public_url
        self._configure_db_webhook_state()
        session = {"name": "default", "status": "WORKING", "config": {"webhooks": [{
            "url": webhook_public_url(),
            "events": ["message", "message.ack", "session.status"],
            "hmac": {"key": self.secret},
        }]}}
        with patch("core.waha._request_json", return_value=session):
            alerts = self.client.get("/api/admin/leads/alerts/")
        webhook = alerts.data["webhook"]
        self.assertTrue(webhook["live_configured"])
        self.assertTrue(webhook["live_events_ok"])
        self.assertTrue(webhook["hmac_matches"])
        self.assertTrue(webhook["healthy"])
        self.assertNotIn(self.secret, str(alerts.data))

    def test_webhook_summary_live_hmac_mismatch_and_unreachable(self):
        from core.waha import webhook_public_url
        self._configure_db_webhook_state()
        session = {"name": "default", "config": {"webhooks": [{
            "url": webhook_public_url(),
            "events": ["message", "message.ack", "session.status"],
            "hmac": {"key": "some-other-key"},
        }]}}
        with patch("core.waha._request_json", return_value=session):
            webhook = self.client.get("/api/admin/leads/alerts/").data["webhook"]
        self.assertTrue(webhook["live_configured"])
        self.assertFalse(webhook["hmac_matches"])
        self.assertFalse(webhook["healthy"])
        with patch("core.waha._request_json", side_effect=WahaError("Could not reach WAHA")):
            webhook = self.client.get("/api/admin/leads/alerts/").data["webhook"]
        self.assertFalse(webhook["healthy"])
        self.assertIn("Could not reach WAHA", webhook["live_error"])

    def test_replies_inbox_only_system_messaged_leads(self):
        # A matched lead that was never messaged through this system must
        # also stay hidden, exactly like an unmatched chat.
        Lead.objects.create(
            business_name="Never Sent Salon", country="Pakistan",
            phone_whatsapp="+92 300 7654321", first_message="Hello",
            status=Lead.Status.NEW,
        )
        with patch("core.waha_webhook.threading.Thread"):
            matched = self.signed_post({
                "id": "evt_inbox_matched", "event": "message", "session": "default",
                "payload": {"id": "m-in-1", "from": "923001234567@c.us", "body": "Assalam o Alaikum, price?", "fromMe": False},
            })
            unmatched = self.signed_post({
                "id": "evt_inbox_unmatched", "event": "message", "session": "default",
                "payload": {"id": "m-in-2", "from": "923009999999@c.us", "body": "Unknown number reply, exact text!", "fromMe": False},
            })
            never_sent = self.signed_post({
                "id": "evt_inbox_never_sent", "event": "message", "session": "default",
                "payload": {"id": "m-in-3", "from": "923007654321@c.us", "body": "Reply from a lead never sent here", "fromMe": False},
            })
            outgoing = self.signed_post({
                "id": "evt_inbox_outgoing", "event": "message", "session": "default",
                "payload": {"id": "m-out-1", "from": "923001234567@c.us", "body": "Our own message", "fromMe": True},
            })
        self.assertEqual(matched.status_code, 200)
        self.assertEqual(unmatched.status_code, 200)
        self.assertEqual(never_sent.status_code, 200)
        self.assertEqual(outgoing.status_code, 200)
        alerts = self.client.get("/api/admin/leads/alerts/")
        inbox = alerts.data["replies_inbox"]
        bodies = [item["body"] for item in inbox]
        self.assertEqual(bodies, ["Assalam o Alaikum, price?"])
        self.assertEqual(alerts.data["replies_unread_count"], 1)
        known = inbox[0]
        self.assertFalse(known["unmatched"])
        self.assertEqual(known["business_name"], "Webhook Salon")
        self.assertIsNotNone(known["pending_draft_id"])
        threads = alerts.data["replies_threads"]
        self.assertEqual(len(threads), 1)
        self.assertEqual(threads[0]["message_count"], 1)
        self.assertEqual(threads[0]["unread_count"], 1)
        self.assertEqual(threads[0]["latest_message"]["body"], "Assalam o Alaikum, price?")
        self.assertEqual(threads[0]["original_message"]["label"], "First message")
        self.assertTrue(threads[0]["original_message"]["body"])
        self.assertIsNotNone(threads[0]["draft"])
        marked = self.client.post(f"/api/admin/leads/replies/{known['id']}/read/", {}, format="json")
        self.assertEqual(marked.status_code, 200)
        self.assertEqual(marked.data["replies_unread_count"], 0)
        marked_all = self.client.post("/api/admin/leads/replies/read-all/", {}, format="json")
        self.assertEqual(marked_all.data["marked_read"], 0)
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual(alerts.data["replies_unread_count"], 0)
        self.assertTrue(all(item["is_read"] for item in alerts.data["replies_inbox"]))
        anon = APIClient()
        self.assertIn(anon.post(f"/api/admin/leads/replies/{known['id']}/read/", {}, format="json").status_code, (401, 403))
        self.assertIn(anon.post("/api/admin/leads/waha/webhook/secret/", {}, format="json").status_code, (401, 403))

    def test_webhook_secret_endpoint_admin_only_for_manual_setup(self):
        response = self.client.post("/api/admin/leads/waha/webhook/secret/", {}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["hmac_key"], self.secret)
        self.assertTrue(response.data["url"].endswith("/api/webhooks/waha/"))
        self.assertEqual(response.data["events"], ["message", "message.ack", "session.status"])
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_dashboard_signed_test(self):
        response = self.client.post("/api/admin/leads/waha/webhook/", {"action": "test"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["ok"])
        self.assertEqual(response.data["webhook"]["last_event_type"], "session.status")


class LeadAIAgentTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(email="ai@example.com", password="test-pass-123")
        self.client.force_authenticate(user=self.admin)
        self.lead = Lead.objects.create(
            business_name="Dubai Dental Care", country="UAE", city="Dubai", niche="Clinic",
            website="https://example.com", phone_whatsapp="+971 50 1234567",
            problem="No online booking, patients wait for WhatsApp replies at night",
            service_needed="booking", language="English", first_message="Stored template should not be copied",
        )

    def test_ai_settings_masked_and_fallback_queue_approval_send(self):
        saved = self.client.patch("/api/admin/leads/settings/", {
            "ai_provider": "openai", "ai_model": "test-model", "ai_api_key": "ai-secret-123",
        }, format="json")
        self.assertTrue(saved.data["ai"]["configured"])
        self.assertNotIn("ai-secret-123", str(saved.data))
        settings_obj = LeadSettings.load()
        self.assertNotIn("ai-secret-123", settings_obj.ai_api_key_encrypted)
        # Provider call mocked: message is AI-written from lead facts.
        with patch("core.lead_ai._call_provider", return_value="Hello Dubai Dental Care, patients messaging at night should not wait until morning. We can add online booking with instant WhatsApp replies. Shall I make a free sample?\nmuhammadabrar.com\nReply STOP to opt out."):
            generated = self.client.post("/api/admin/leads/ai/queue/", {"lead_ids": [self.lead.id], "kind": "first"}, format="json")
        self.assertEqual(generated.status_code, 201)
        message = generated.data["created"][0]
        self.assertEqual(message["source"], "ai")
        self.assertIn("No online booking", message["prompt"])
        self.assertNotIn("Stored template", message["output"])
        # Approval gate.
        with patch("core.lead_views.waha_send_text") as send:
            blocked = self.client.post(f"/api/admin/leads/ai/{message['id']}/", {"action": "send"}, format="json")
        self.assertEqual(blocked.status_code, 400)
        send.assert_not_called()
        approved = self.client.post(f"/api/admin/leads/ai/{message['id']}/", {"action": "approve"}, format="json")
        self.assertEqual(approved.data["message"]["status"], "approved")
        with patch.dict(os.environ, {"WAHA_BASE_URL": "https://waha.example.com"}), patch(
            "core.lead_views.waha_send_text", return_value={"id": "m1"}
        ):
            sent = self.client.post(f"/api/admin/leads/ai/{message['id']}/", {"action": "send"}, format="json")
        self.assertEqual(sent.status_code, 200)
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, Lead.Status.SENT)
        self.assertIsNotNone(self.lead.system_sent_at)
        self.assertIn("Dubai Dental Care", self.lead.last_outbound_message)

    def test_fallback_is_clearly_labelled(self):
        LeadSettings.load().save()
        with patch.dict(os.environ, {"OPENAI_API_KEY": "", "AI_PROVIDER": "template"}):
            generated = self.client.post("/api/admin/leads/ai/queue/", {"lead_ids": [self.lead.id]}, format="json")
        self.assertEqual(generated.data["created"][0]["source"], "fallback")
        self.assertIn("fallback", generated.data["created"][0]["error"].lower())
        self.assertIn("Dubai Dental Care", generated.data["created"][0]["output"])

    def test_followup_only_system_messaged_and_due(self):
        from datetime import timedelta
        from django.utils import timezone
        manual = Lead.objects.create(
            business_name="Manual Salon", phone_whatsapp="+92 300 9999999",
            status=Lead.Status.SENT, sent_at=timezone.now() - timedelta(days=3),
        )
        generated = self.client.post("/api/admin/leads/ai/queue/", {"lead_ids": [manual.id], "kind": "followup"}, format="json")
        self.assertEqual(generated.status_code, 400)
        self.assertIn("Not messaged through this system", generated.data["excluded"][0]["reason"])
        self.lead.status = Lead.Status.SENT
        self.lead.sent_at = timezone.now() - timedelta(days=3)
        self.lead.system_sent_at = self.lead.sent_at
        self.lead.last_outbound_message = "First system message"
        self.lead.save()
        with patch.dict(os.environ, {"OPENAI_API_KEY": "", "AI_PROVIDER": "template"}):
            due = self.client.post("/api/admin/leads/ai/queue/", {"lead_ids": [self.lead.id], "kind": "followup"}, format="json")
        self.assertEqual(due.status_code, 201)
        self.assertEqual(due.data["created"][0]["kind"], "followup_day2")
        self.assertIn("First system message", due.data["created"][0]["prompt"])
        # Reply stops follow-up generation.
        self.lead.status = Lead.Status.REPLIED
        self.lead.save()
        blocked = self.client.post("/api/admin/leads/ai/queue/", {"lead_ids": [self.lead.id], "kind": "followup"}, format="json")
        self.assertEqual(blocked.status_code, 400)

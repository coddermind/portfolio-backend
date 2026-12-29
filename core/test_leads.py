import io
import os
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from core.lead_views import _run_bulk_job
from core.models import Lead, LeadBulkSendJob, LeadSendLog, LeadSettings, User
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
        response = self.client.patch("/api/admin/leads/settings/", {"waha_base_url":"https://waha.example.com/","waha_session":"sales","waha_api_key":"secret-key-123"}, format="json")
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
        alerts = self.client.get("/api/admin/leads/alerts/")
        self.assertEqual(alerts.data["pending_drafts"], 4)

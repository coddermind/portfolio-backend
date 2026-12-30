from django.conf import settings
from django.contrib import admin
from django.urls import path, re_path

from core.blog_views import public_blog_detail, public_blog_list
from core.education_views import (
    admin_education_detail_view,
    admin_education_list_view,
)
from core.lead_views import (
    admin_lead_ai_message_view,
    admin_lead_ai_queue_view,
    admin_lead_ai_send_approved_view,
    admin_lead_alerts_view,
    admin_lead_bulk_job_view,
    admin_lead_draft_detail_view,
    admin_lead_followup_view,
    admin_lead_generate_sequence_view,
    admin_lead_log_reply_view,
    admin_lead_replies_read_all_view,
    admin_lead_reply_draft_view,
    admin_lead_reply_media_view,
    admin_lead_reply_read_view,
    admin_lead_detail_view,
    admin_lead_send_view,
    admin_lead_settings_view,
    admin_leads_bulk_send_view,
    admin_leads_export_view,
    admin_leads_import_view,
    admin_leads_list_view,
    admin_waha_session_view,
    admin_waha_status_view,
    admin_waha_test_view,
    admin_waha_webhook_secret_view,
    admin_waha_webhook_view,
    waha_webhook_view,
)
from core.media_views import serve_local_media
from core.project_views import (
    admin_projects_detail_view,
    admin_projects_list_view,
    public_project_detail,
    public_projects_list,
)
from core.service_views import public_service_detail, public_services_list
from core.views import (
    admin_password_view,
    admin_profile_view,
    contact_submit,
    csrf_view,
    login_view,
    logout_view,
    me_view,
    public_education,
    public_hero_metrics,
    public_profile,
    public_skills,
    public_social_links,
)

urlpatterns = [
    # Public APIs
    path("api/profile/public/", public_profile, name="public_profile"),
    path("api/skills/", public_skills, name="public_skills"),
    path("api/education/", public_education, name="public_education"),
    path("api/hero-metrics/", public_hero_metrics, name="public_hero_metrics"),
    path("api/social-links/", public_social_links, name="public_social_links"),
    path("api/projects/", public_projects_list, name="public_projects_list"),
    path("api/projects/<slug:slug>/", public_project_detail, name="public_project_detail"),
    path("api/services/", public_services_list, name="public_services_list"),
    path("api/services/<slug:slug>/", public_service_detail, name="public_service_detail"),
    path("api/blog/", public_blog_list, name="public_blog_list"),
    path("api/blog/<slug:slug>/", public_blog_detail, name="public_blog_detail"),
    path("api/contact/", contact_submit, name="contact_submit"),
    path("api/webhooks/waha/", waha_webhook_view, name="waha_webhook"),
    # Auth
    path("api/auth/csrf/", csrf_view, name="api_csrf"),
    path("api/auth/login/", login_view, name="api_login"),
    path("api/auth/logout/", logout_view, name="api_logout"),
    path("api/auth/me/", me_view, name="api_me"),
    # Admin APIs
    path("api/admin/profile/", admin_profile_view, name="admin_profile"),
    path("api/admin/profile/password/", admin_password_view, name="admin_password"),
    path("api/admin/projects/", admin_projects_list_view, name="admin_projects_list"),
    path("api/admin/projects/<int:pk>/", admin_projects_detail_view, name="admin_projects_detail"),
    path("api/admin/education/", admin_education_list_view, name="admin_education_list"),
    path("api/admin/education/<int:pk>/", admin_education_detail_view, name="admin_education_detail"),
    path("api/admin/leads/", admin_leads_list_view, name="admin_leads_list"),
    path("api/admin/leads/import/", admin_leads_import_view, name="admin_leads_import"),
    path("api/admin/leads/export/", admin_leads_export_view, name="admin_leads_export"),
    path("api/admin/leads/settings/", admin_lead_settings_view, name="admin_lead_settings"),
    path("api/admin/leads/waha/status/", admin_waha_status_view, name="admin_waha_status"),
    path("api/admin/leads/waha/test/", admin_waha_test_view, name="admin_waha_test"),
    path("api/admin/leads/waha/session/", admin_waha_session_view, name="admin_waha_session"),
    path("api/admin/leads/waha/webhook/", admin_waha_webhook_view, name="admin_waha_webhook"),
    path("api/admin/leads/waha/webhook/secret/", admin_waha_webhook_secret_view, name="admin_waha_webhook_secret"),
    path("api/admin/leads/replies/read-all/", admin_lead_replies_read_all_view, name="admin_lead_replies_read_all"),
    path("api/admin/leads/replies/<int:event_id>/media/", admin_lead_reply_media_view, name="admin_lead_reply_media"),
    path("api/admin/leads/replies/<int:event_id>/read/", admin_lead_reply_read_view, name="admin_lead_reply_read"),
    path("api/admin/leads/ai/queue/", admin_lead_ai_queue_view, name="admin_lead_ai_queue"),
    path("api/admin/leads/ai/send-approved/", admin_lead_ai_send_approved_view, name="admin_lead_ai_send_approved"),
    path("api/admin/leads/ai/<int:message_id>/", admin_lead_ai_message_view, name="admin_lead_ai_message"),
    path("api/admin/leads/bulk-send/", admin_leads_bulk_send_view, name="admin_leads_bulk_send"),
    path("api/admin/leads/bulk-send/<int:job_id>/", admin_lead_bulk_job_view, name="admin_lead_bulk_job"),
    path("api/admin/leads/<int:pk>/", admin_lead_detail_view, name="admin_lead_detail"),
    path("api/admin/leads/<int:pk>/send/", admin_lead_send_view, name="admin_lead_send"),
    path("api/admin/leads/alerts/", admin_lead_alerts_view, name="admin_lead_alerts"),
    path("api/admin/leads/<int:pk>/followup/", admin_lead_followup_view, name="admin_lead_followup"),
    path("api/admin/leads/<int:pk>/generate-sequence/", admin_lead_generate_sequence_view, name="admin_lead_generate_sequence"),
    path("api/admin/leads/<int:pk>/log-reply/", admin_lead_log_reply_view, name="admin_lead_log_reply"),
    path("api/admin/leads/<int:pk>/reply-draft/", admin_lead_reply_draft_view, name="admin_lead_reply_draft"),
    path("api/admin/leads/drafts/<int:draft_id>/", admin_lead_draft_detail_view, name="admin_lead_draft_detail"),
    # Django admin
    path("django-admin/", admin.site.urls),
]

if not settings.USE_REMOTE_MEDIA:
    urlpatterns += [
        path("api/media/<path:path>", serve_local_media, name="serve_local_media"),
        re_path(r"^media/(?P<path>.*)$", serve_local_media, name="serve_legacy_media"),
    ]

"""Add WhatsApp Automation service with demo video."""

from django.db import migrations
from django.db.models import F

from core.humanized_copy import SERVICES

SLUG = "whatsapp-automation"
ORDER = 1
VIDEO_URL = "https://muhammadabrar.com/videos/services/whatsapp-automation-voiced-v1.mp4"


def add_service(apps, schema_editor):
    Service = apps.get_model("core", "Service")
    ServiceMedia = apps.get_model("core", "ServiceMedia")
    copy = SERVICES[SLUG]
    if not Service.objects.filter(slug=SLUG).exists():
        Service.objects.filter(order__gte=ORDER).update(order=F("order") + 1)
    service, _ = Service.objects.update_or_create(
        slug=SLUG,
        defaults={
            "title": copy["title"],
            "tagline": copy["tagline"],
            "description": copy["description"],
            "costing_you": copy["costing_you"],
            "what_changes": copy["what_changes"],
            "cta_text": copy["cta_text"],
            "icon": "chat",
            "tech_stack": ["Order updates", "OTP codes", "AI replies", "Human handover"],
            "order": ORDER,
            "is_published": True,
        },
    )
    children = (
        ("ServiceDeliverable", copy["deliverables"], ("title", "description")),
        ("ServiceProcessStep", copy["process_steps"], ("title", "description")),
        ("ServiceUseCase", copy["use_cases"], ("title", "description")),
        ("ServiceFAQ", copy["faqs"], ("question", "answer")),
    )
    for model_name, rows, fields in children:
        model = apps.get_model("core", model_name)
        for order, values in enumerate(rows):
            model.objects.update_or_create(
                service=service, order=order, defaults=dict(zip(fields, values))
            )
    caption, alt_text = copy["media"][0]
    ServiceMedia.objects.update_or_create(
        service=service,
        order=0,
        defaults={
            "media_type": "video",
            "featured": True,
            "caption": caption,
            "alt_text": alt_text,
            "external_url": VIDEO_URL,
        },
    )


class Migration(migrations.Migration):
    dependencies = [("core", "0025_ai_marketing_operations_project")]
    operations = [migrations.RunPython(add_service, migrations.RunPython.noop)]

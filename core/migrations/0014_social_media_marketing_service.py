"""Add the social media marketing automation service.

Copy comes from core.humanized_copy so the live database and fresh
seeds match. Idempotent: re-running updates the same rows. Existing
services keep their relative order, shifted down by one to make room
at position 1 the first time this runs.
"""

from django.db import migrations
from django.db.models import F

from core.humanized_copy import SERVICES

SLUG = "social-media-marketing-automation"
ORDER = 1


def add_service(apps, schema_editor):
    Service = apps.get_model("core", "Service")
    copy = SERVICES[SLUG]

    existed = Service.objects.filter(slug=SLUG).exists()
    if not existed:
        Service.objects.filter(order__gte=ORDER).update(order=F("order") + 1)

    service, _ = Service.objects.update_or_create(
        slug=SLUG,
        defaults={
            "title": copy["title"],
            "tagline": copy["tagline"],
            "description": copy["description"],
            "cta_text": copy["cta_text"],
            "icon": "campaign",
            "tech_stack": [
                "Meta Graph API",
                "LinkedIn API",
                "Django",
                "AI Content",
                "Scheduling",
            ],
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
                service=service,
                order=order,
                defaults=dict(zip(fields, values)),
            )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0013_profile_human_defaults"),
    ]

    operations = [
        migrations.RunPython(add_service, migrations.RunPython.noop),
    ]

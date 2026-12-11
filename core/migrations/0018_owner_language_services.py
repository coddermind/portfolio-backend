"""Owner-language service copy: loss first, gain second.

Adds costing_you / what_changes to Service and refreshes every service
(title, tagline, description, costing, gain, CTA, plain tool list,
children, media captions) from core.humanized_copy /
core.service_defaults, so the live database and fresh seeds match.
Slugs are unchanged, so no redirects are needed. Child rows beyond the
new copy are deleted so stale items never survive a shorter list.
Idempotent: safe to re-run.
"""

from django.db import migrations, models

from core.humanized_copy import SERVICES
from core.service_defaults import DEFAULT_SERVICES

DEFAULTS_BY_SLUG = {payload["slug"]: payload for payload in DEFAULT_SERVICES}


def refresh_copy(apps, schema_editor):
    Service = apps.get_model("core", "Service")
    ServiceMedia = apps.get_model("core", "ServiceMedia")

    for slug, copy in SERVICES.items():
        payload = DEFAULTS_BY_SLUG.get(slug, {})
        service, _ = Service.objects.update_or_create(
            slug=slug,
            defaults={
                "title": copy["title"],
                "tagline": copy["tagline"],
                "description": copy["description"],
                "costing_you": copy["costing_you"],
                "what_changes": copy["what_changes"],
                "cta_text": copy["cta_text"],
                "icon": payload.get("icon", "smart_toy"),
                "tech_stack": payload.get("tech_stack", []),
                "order": payload.get("order", 0),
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
            model.objects.filter(service=service, order__gte=len(rows)).delete()

        for order, (caption, alt_text) in enumerate(copy.get("media", [])):
            ServiceMedia.objects.filter(service=service, order=order).update(
                caption=caption,
                alt_text=alt_text,
            )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0017_lightweight_voiced_videos"),
    ]

    operations = [
        migrations.AddField(
            model_name="service",
            name="costing_you",
            field=models.TextField(
                blank=True,
                default="",
                help_text="What the current situation may be costing the owner. Blank hides the section.",
            ),
        ),
        migrations.AddField(
            model_name="service",
            name="what_changes",
            field=models.TextField(
                blank=True,
                default="",
                help_text="What improves after this service. Blank hides the section.",
            ),
        ),
        migrations.RunPython(refresh_copy, migrations.RunPython.noop),
    ]

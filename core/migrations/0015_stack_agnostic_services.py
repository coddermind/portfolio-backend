"""Reposition stack-bound services as full-grade, stack-agnostic offers.

Renames (slug and title), preserving the service row, its child rows and
its media:
  shopify-technical-seo-automation -> online-stores-ecommerce
  nextjs-nuxt-websites             -> websites-web-platforms
  django-backend-development       -> custom-software-backend-systems

Also refreshes copy, tech_stack lists, order and media captions for every
service from core.humanized_copy / core.service_defaults, so the live
database and fresh seeds match. Idempotent: safe to re-run.
"""

from django.db import migrations

from core.humanized_copy import SERVICES
from core.service_defaults import DEFAULT_SERVICES

RENAMES = {
    "shopify-technical-seo-automation": "online-stores-ecommerce",
    "nextjs-nuxt-websites": "websites-web-platforms",
    "django-backend-development": "custom-software-backend-systems",
}

DEFAULTS_BY_SLUG = {payload["slug"]: payload for payload in DEFAULT_SERVICES}


def reposition(apps, schema_editor):
    Service = apps.get_model("core", "Service")
    ServiceMedia = apps.get_model("core", "ServiceMedia")

    for old_slug, new_slug in RENAMES.items():
        old = Service.objects.filter(slug=old_slug).first()
        if old is None:
            continue
        if Service.objects.filter(slug=new_slug).exists():
            # Both exist (should not happen): keep the new identity live,
            # retire the old one without deleting its data.
            old.is_published = False
            old.save(update_fields=["is_published"])
        else:
            old.slug = new_slug
            old.save(update_fields=["slug"])

    for slug, copy in SERVICES.items():
        payload = DEFAULTS_BY_SLUG.get(slug, {})
        service, _ = Service.objects.update_or_create(
            slug=slug,
            defaults={
                "title": copy["title"],
                "tagline": copy["tagline"],
                "description": copy["description"],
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

        for order, (caption, alt_text) in enumerate(copy.get("media", [])):
            ServiceMedia.objects.filter(service=service, order=order).update(
                caption=caption,
                alt_text=alt_text,
            )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0014_social_media_marketing_service"),
    ]

    operations = [
        migrations.RunPython(reposition, migrations.RunPython.noop),
    ]

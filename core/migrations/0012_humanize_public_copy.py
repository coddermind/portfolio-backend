"""Rewrite public copy in a plain, human voice.

Keyed by slug (services/projects) and order (child rows), so it only
touches the text fields named here. Facts, prices, features and
anonymized project names stay as they are. Safe to re-run: running it
again writes the same values.
"""

from django.db import migrations

from core.humanized_copy import EDUCATION_DESCRIPTION, PROFILE, PROJECTS, SERVICES


def _update_children(service, relation_model, rows, fields):
    for order, values in enumerate(rows):
        relation_model.objects.filter(service=service, order=order).update(
            **dict(zip(fields, values))
        )


def humanize(apps, schema_editor):
    Service = apps.get_model("core", "Service")
    ServiceDeliverable = apps.get_model("core", "ServiceDeliverable")
    ServiceProcessStep = apps.get_model("core", "ServiceProcessStep")
    ServiceUseCase = apps.get_model("core", "ServiceUseCase")
    ServiceFAQ = apps.get_model("core", "ServiceFAQ")
    ServiceMedia = apps.get_model("core", "ServiceMedia")
    Project = apps.get_model("core", "Project")
    EducationItem = apps.get_model("core", "EducationItem")
    Profile = apps.get_model("core", "Profile")

    for slug, copy in SERVICES.items():
        service = Service.objects.filter(slug=slug).first()
        if not service:
            continue
        for field in ("title", "tagline", "description", "cta_text"):
            setattr(service, field, copy[field])
        service.save(update_fields=["title", "tagline", "description", "cta_text"])
        _update_children(service, ServiceDeliverable, copy["deliverables"], ("title", "description"))
        _update_children(service, ServiceProcessStep, copy["process_steps"], ("title", "description"))
        _update_children(service, ServiceUseCase, copy["use_cases"], ("title", "description"))
        _update_children(service, ServiceFAQ, copy["faqs"], ("question", "answer"))
        _update_children(service, ServiceMedia, copy["media"], ("caption", "alt_text"))

    for slug, copy in PROJECTS.items():
        Project.objects.filter(slug=slug).update(**copy)

    for item in EducationItem.objects.all():
        period = item.period.replace("\u2014", "-").replace("\u2013", "-")
        EducationItem.objects.filter(pk=item.pk).update(
            period=period,
            description=EDUCATION_DESCRIPTION,
        )

    Profile.objects.all().update(**PROFILE)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0011_seed_service_media"),
    ]

    operations = [
        migrations.RunPython(humanize, migrations.RunPython.noop),
    ]

"""Point service explainer videos at the voiced versions.

The voiced files (same visuals, professional English voiceover added) are
served from the frontend at muhammadabrar.com/videos/services/. Posters
and captions stay as they are. Idempotent: safe to re-run.
"""

from django.db import migrations, models

VOICED = {
    ("online-stores-ecommerce", 0): "online-stores-ecommerce-voiced.mp4",
    ("websites-web-platforms", 0): "websites-web-platforms-voiced.mp4",
    ("custom-software-backend-systems", 0): "custom-software-backend-systems-voiced.mp4",
    ("ai-automation", 0): "ai-automation-voiced.mp4",
    ("ai-automation", 1): "ai-automation-documents-voiced.mp4",
    ("ai-agents", 0): "ai-agents-voiced.mp4",
    ("rag-ai-chatbots", 0): "rag-ai-chatbots-voiced.mp4",
    ("api-integrations", 0): "api-integrations-voiced.mp4",
}

BASE = "https://muhammadabrar.com/videos/services/"


def set_voiced_urls(apps, schema_editor):
    ServiceMedia = apps.get_model("core", "ServiceMedia")
    for (slug, order), filename in VOICED.items():
        ServiceMedia.objects.filter(
            service__slug=slug, media_type="video", order=order
        ).update(external_url=BASE + filename)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0015_stack_agnostic_services"),
    ]

    operations = [
        migrations.AddField(
            model_name="servicemedia",
            name="external_url",
            field=models.URLField(
                blank=True,
                default="",
                help_text="Optional hosted URL that overrides the uploaded file, used for voiced explainer videos served from the frontend.",
            ),
        ),
        migrations.RunPython(set_voiced_urls, migrations.RunPython.noop),
    ]

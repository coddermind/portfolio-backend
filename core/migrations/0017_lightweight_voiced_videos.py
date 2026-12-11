"""Point service explainer videos at the lightweight v2 encodes.

Same visuals and voiceover, re-encoded for the web (H.264 CRF 28,
tune animation, capped peak bitrate, 64k mono AAC): roughly a third
of the previous file size, so pages stay fast and playback is smooth
on low data. Versioned filenames make the one-year immutable cache
on /videos/* safe. Posters and captions stay as they are.
Idempotent: safe to re-run.
"""

from django.db import migrations

VOICED_V2 = {
    ("online-stores-ecommerce", 0): "online-stores-ecommerce-voiced-v2.mp4",
    ("websites-web-platforms", 0): "websites-web-platforms-voiced-v2.mp4",
    ("custom-software-backend-systems", 0): "custom-software-backend-systems-voiced-v2.mp4",
    ("ai-automation", 0): "ai-automation-voiced-v2.mp4",
    ("ai-automation", 1): "ai-automation-documents-voiced-v2.mp4",
    ("ai-agents", 0): "ai-agents-voiced-v2.mp4",
    ("rag-ai-chatbots", 0): "rag-ai-chatbots-voiced-v2.mp4",
    ("api-integrations", 0): "api-integrations-voiced-v2.mp4",
}

BASE = "https://muhammadabrar.com/videos/services/"


def set_voiced_v2_urls(apps, schema_editor):
    ServiceMedia = apps.get_model("core", "ServiceMedia")
    for (slug, order), filename in VOICED_V2.items():
        ServiceMedia.objects.filter(
            service__slug=slug, media_type="video", order=order
        ).update(external_url=BASE + filename)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0016_voiced_service_videos"),
    ]

    operations = [
        migrations.RunPython(set_voiced_v2_urls, migrations.RunPython.noop),
    ]

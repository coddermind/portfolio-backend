"""Point service videos at the owner-language v3 remakes.

Each video now opens with the loss in plain owner words, shows a
concrete example, then the system fixing it and the gain. Same voice,
same lightweight encode (720p, CRF 28, 64k mono AAC, faststart),
versioned filenames for the immutable /videos/* cache. Captions are
rewritten in the same plain language. Idempotent: safe to re-run.
"""

from django.db import migrations

BASE = "https://muhammadabrar.com/videos/services/"

VOICED_V3 = {
    ("online-stores-ecommerce", 0): (
        "online-stores-ecommerce-voiced-v3.mp4",
        "A full cart left behind, then a store that follows up, confirms "
        "orders and shows the real margin on every sale.",
    ),
    ("websites-web-platforms", 0): (
        "websites-web-platforms-voiced-v3.mp4",
        "Visitors who leave without enquiring, then a clear website where "
        "booking or asking for a quote takes one tap.",
    ),
    ("custom-software-backend-systems", 0): (
        "custom-software-backend-systems-voiced-v3.mp4",
        "Spreadsheets running the business, then one system for customers, "
        "jobs and reports, built around how you already work.",
    ),
    ("ai-automation", 0): (
        "ai-automation-voiced-v3.mp4",
        "Chasing invoices at night, then reminders and follow-ups that "
        "happen on time while you approve anything important.",
    ),
    ("ai-automation", 1): (
        "ai-automation-documents-voiced-v3.mp4",
        "Invoices typed up by hand, then read for you and checked, with "
        "anything odd flagged for a person.",
    ),
    ("ai-agents", 0): (
        "ai-agents-voiced-v3.mp4",
        "An enquiry at 9pm answered tomorrow, then a fast first reply day "
        "or night, with your team stepping in when it matters.",
    ),
    ("rag-ai-chatbots", 0): (
        "rag-ai-chatbots-voiced-v3.mp4",
        "The same questions all day, then correct answers from your own "
        "prices and policies, in seconds.",
    ),
    ("api-integrations", 0): (
        "api-integrations-voiced-v3.mp4",
        "Copy and paste all day, then your tools passing orders, stock and "
        "payments to each other on their own.",
    ),
}


def set_voiced_v3_urls(apps, schema_editor):
    ServiceMedia = apps.get_model("core", "ServiceMedia")
    for (slug, order), (filename, caption) in VOICED_V3.items():
        ServiceMedia.objects.filter(
            service__slug=slug, media_type="video", order=order
        ).update(external_url=BASE + filename, caption=caption)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0018_owner_language_services"),
    ]

    operations = [
        migrations.RunPython(set_voiced_v3_urls, migrations.RunPython.noop),
    ]

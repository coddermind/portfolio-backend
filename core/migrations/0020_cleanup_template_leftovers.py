"""Clean template-leftover rows from the live database.

Social links still pointed at placeholder accounts, and the hero metrics
carried invented numbers from the original template. This replaces them
with the owner's real accounts and honest, verifiable counts, matching
core/content_defaults.py. Education is only touched if a row still names
the template institution; the live row already has the real degree.

Idempotent: safe to re-run. Rows already correct are left alone, and
rows the owner edited to something else are not overwritten.
"""

from django.db import migrations

# platform -> (placeholder markers, real url, real label, plain description)
SOCIAL_FIXES = {
    "email": (
        ("hello@abrar.ai",),
        "mailto:contact@muhammadabrar.com",
        "contact@muhammadabrar.com",
        "Best for project details and anything you want in writing.",
    ),
    "linkedin": (
        ("linkedin.com/in/abrar", "https://linkedin.com"),
        "https://www.linkedin.com/in/muhammad-abrar-ai-dev",
        "linkedin.com/in/muhammad-abrar-ai-dev",
        "Connect with me on LinkedIn.",
    ),
    "github": (
        ("github.com/abrar-ai", "https://github.com"),
        "https://github.com/coddermind",
        "github.com/coddermind",
        "Some of my code and the work behind this site.",
    ),
}

# Invented template hero metrics, matched by label or value.
INVENTED_METRIC_LABELS = {"RAG Accuracy", "Agent Architecture", "Production Systems"}
INVENTED_METRIC_VALUES = {"99.2%"}

# Honest counts: projects and services actually shown on the site.
HONEST_METRICS = [
    {"value": "10", "label": "Projects on this site", "color": "", "order": 0},
    {"value": "8", "label": "Service areas", "color": "#4cd7f6", "order": 1},
]


def cleanup(apps, schema_editor):
    SocialLink = apps.get_model("core", "SocialLink")
    HeroMetric = apps.get_model("core", "HeroMetric")
    EducationItem = apps.get_model("core", "EducationItem")

    for link in SocialLink.objects.all():
        fix = SOCIAL_FIXES.get(link.platform)
        if not fix:
            continue
        markers, url, label, description = fix
        haystack = f"{link.url} {link.label}"
        # Only rewrite rows that still carry a placeholder marker, or the
        # bare-domain placeholder URL. Owner-edited rows stay untouched.
        is_placeholder = any(marker in haystack for marker in markers) or (
            link.url.rstrip("/") in ("https://linkedin.com", "https://github.com")
        )
        if is_placeholder and (link.url != url or link.label != label):
            link.url = url
            link.label = label
            link.description = description
            link.save(update_fields=["url", "label", "description"])

    for metric in HeroMetric.objects.all():
        if metric.label in INVENTED_METRIC_LABELS or metric.value in INVENTED_METRIC_VALUES:
            metric.delete()

    for spec in HONEST_METRICS:
        HeroMetric.objects.get_or_create(
            label=spec["label"],
            defaults={
                "value": spec["value"],
                "color": spec["color"],
                "order": spec["order"],
                "is_active": True,
            },
        )

    # Live education is already correct; only fix a template row if present.
    for item in EducationItem.objects.filter(institution__icontains="NASTP"):
        item.period = "2022-2026"
        item.institution = "Superior University Lahore"
        item.degree = "BS Artificial Intelligence"
        item.specialization = "Artificial Intelligence"
        item.tags = ["Agentic AI", "Neural Networks", "ML Pipelines", "Deep Learning"]
        item.description = (
            "My degree focused on artificial intelligence. Machine learning, "
            "neural networks, and how AI agents are built and put to work in "
            "real systems."
        )
        item.save()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0019_owner_language_videos"),
    ]

    operations = [
        migrations.RunPython(cleanup, migrations.RunPython.noop),
    ]

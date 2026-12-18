from django.db import migrations, models
from django.db.models import F


def seed_forward(apps, schema_editor):
    from core.humanized_copy import PROJECTS

    Project = apps.get_model("core", "Project")
    copy = PROJECTS["ai-marketing-operations-system"]
    # Make room at the top so this is the first project shown.
    Project.objects.exclude(slug="ai-marketing-operations-system").update(
        order=F("order") + 1
    )
    Project.objects.update_or_create(
        slug="ai-marketing-operations-system",
        defaults={
            "order": 1,
            "title": "AI Marketing and Operations System",
            "year": 2026,
            "category": "AI Agents",
            "short_description": copy["short_description"],
            "full_description": copy["full_description"],
            "goal": copy["goal"],
            "result": copy["result"],
            "image_external_url": (
                "https://muhammadabrar.com/project-covers/"
                "ai-marketing-operations-system.webp"
            ),
            "tags": [
                "AI Marketing Agents",
                "Social Media Automation",
                "CRM and Client Portal",
                "Knowledge Base and RAG",
                "Invoicing Automation",
                "Web Platform and Admin Panel",
            ],
            "architecture": [],
            "pipeline_steps": [],
            "metrics": [],
            "is_active": True,
        },
    )


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0024_blog_cover_external_url"),
    ]

    operations = [
        migrations.AddField(
            model_name="project",
            name="image_external_url",
            field=models.URLField(
                blank=True,
                default="",
                help_text="Cover hosted elsewhere (e.g. frontend public folder). Uploaded image wins.",
            ),
        ),
        migrations.RunPython(seed_forward, migrations.RunPython.noop),
    ]

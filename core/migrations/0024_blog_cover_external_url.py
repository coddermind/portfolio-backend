from django.db import migrations, models


def seed_forward(apps, schema_editor):
    from core.blog_defaults import seed_blog_posts

    seed_blog_posts(apps)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0023_seed_blog_posts"),
    ]

    operations = [
        migrations.AddField(
            model_name="blogpost",
            name="cover_external_url",
            field=models.URLField(
                blank=True,
                default="",
                help_text="Cover hosted elsewhere (e.g. frontend public folder). Uploaded cover wins.",
            ),
        ),
        migrations.RunPython(seed_forward, migrations.RunPython.noop),
    ]

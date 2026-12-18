from django.db import migrations


def seed_forward(apps, schema_editor):
    from core.blog_defaults import seed_blog_posts

    seed_blog_posts(apps)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0022_blog_post"),
    ]

    operations = [
        migrations.RunPython(seed_forward, migrations.RunPython.noop),
    ]

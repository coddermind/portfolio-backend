"""Clear the old skills CV from the profile.

The public site now links a business profile PDF instead of the old CV,
and the old CV file has been deleted from media storage at the owner's
request. Clear the stored cv_file reference so the public API no longer
hands out a link to the deleted file. Only the old CV filename is
cleared; a different file uploaded later through admin is left alone.

Idempotent: safe to re-run.
"""

from django.db import migrations

OLD_CV_MARKER = "Muhammad_Abrar_CV"


def clear_old_cv(apps, schema_editor):
    Profile = apps.get_model("core", "Profile")
    for profile in Profile.objects.all():
        name = profile.cv_file.name if profile.cv_file else ""
        if name and OLD_CV_MARKER in name:
            profile.cv_file = None
            profile.save(update_fields=["cv_file"])


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0020_cleanup_template_leftovers"),
    ]

    operations = [
        migrations.RunPython(clear_old_cv, migrations.RunPython.noop),
    ]

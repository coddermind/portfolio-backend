from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0032_webhook_rejected_diagnostics")]
    operations = [
        migrations.AddField(
            model_name="leadwebhookevent",
            name="read_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]

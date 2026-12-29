from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0031_lead_ai_agent_queue")]
    operations = [
        migrations.AddField(model_name="leadsettings", name="webhook_last_rejected_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="leadsettings", name="webhook_last_rejected_reason", field=models.CharField(blank=True, default="", max_length=300)),
    ]

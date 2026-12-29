from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies=[("core","0028_lead_categories_followups_drafts")]
    operations=[
        migrations.AddField(model_name="leadsettings",name="waha_base_url",field=models.CharField(blank=True,default="",max_length=500)),
        migrations.AddField(model_name="leadsettings",name="waha_session",field=models.CharField(blank=True,default="",max_length=120)),
        migrations.AddField(model_name="leadsettings",name="waha_api_key_encrypted",field=models.TextField(blank=True,default="")),
    ]

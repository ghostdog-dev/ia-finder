from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0011_aifindertool_note'),
    ]

    operations = [
        migrations.AddField(
            model_name='aifindertool',
            name='order',
            field=models.IntegerField(blank=True, null=True),
        ),
    ]

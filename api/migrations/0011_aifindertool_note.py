from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0010_security_reset_code_and_image_validators'),
    ]

    operations = [
        migrations.AddField(
            model_name='aifindertool',
            name='note',
            field=models.DecimalField(blank=True, decimal_places=1, max_digits=3, null=True),
        ),
    ]

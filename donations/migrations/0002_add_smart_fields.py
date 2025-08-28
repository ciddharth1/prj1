# Generated migration for new smart fields

from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('donations', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='fooddonation',
            name='weight_kg',
            field=models.DecimalField(decimal_places=2, default=1.0, help_text='Weight in kilograms', max_digits=6),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='fooddonation',
            name='cooking_time',
            field=models.DateTimeField(default=django.utils.timezone.now, help_text='When the food was cooked'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='fooddonation',
            name='smart_expiry_date',
            field=models.DateTimeField(blank=True, help_text='AI-calculated expiry based on weather', null=True),
        ),
    ]

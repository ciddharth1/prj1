# Generated migration for NGO vehicle fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('ngos', '0002_deliverytracking'),
    ]

    operations = [
        migrations.AddField(
            model_name='ngoprofile',
            name='has_bike',
            field=models.BooleanField(default=False, help_text='Organization has bikes for small deliveries'),
        ),
        migrations.AddField(
            model_name='ngoprofile',
            name='has_van',
            field=models.BooleanField(default=False, help_text='Organization has vans for large deliveries'),
        ),
        migrations.AddField(
            model_name='ngoprofile',
            name='max_delivery_radius_km',
            field=models.PositiveIntegerField(default=25, help_text='Maximum delivery radius in kilometers'),
        ),
    ]

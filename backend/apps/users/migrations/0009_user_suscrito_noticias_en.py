from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("users", "0008_user_phone"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="suscrito_noticias_en",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]

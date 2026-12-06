import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("flights", "0005_imagenes_noticias_y_rutas_regreso"),
        ("sales", "0011_rescheduling_resolution"),
    ]

    operations = [
        migrations.AddField(
            model_name="historialbusqueda",
            name="destino_ciudad",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="historial_busquedas_destino",
                to="flights.ciudad",
            ),
        ),
        migrations.AddField(
            model_name="historialbusqueda",
            name="origen_ciudad",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="historial_busquedas_origen",
                to="flights.ciudad",
            ),
        ),
    ]

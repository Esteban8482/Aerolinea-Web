import django.db.models.deletion
from django.db import migrations, models

from apps.flights.catalogo import cargar_catalogo


def actualizar_catalogo_rutas_e_imagenes(apps, schema_editor):
    cargar_catalogo(apps)


class Migration(migrations.Migration):
    dependencies = [
        ("flights", "0004_ciudad_locality"),
    ]

    operations = [
        migrations.AddField(
            model_name="ciudad",
            name="imagen_url",
            field=models.CharField(blank=True, default="", max_length=255),
        ),
        migrations.AddField(
            model_name="vuelo",
            name="imagen_url",
            field=models.CharField(blank=True, default="", max_length=255),
        ),
        migrations.AddField(
            model_name="noticiavuelo",
            name="promotion",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="noticias",
                to="flights.promotion",
            ),
        ),
        migrations.RunPython(
            actualizar_catalogo_rutas_e_imagenes,
            migrations.RunPython.noop,
        ),
    ]

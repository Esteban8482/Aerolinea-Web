from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.flights.models import ClaseTiquete
from apps.flights.serializers import SillaSerializer, VueloListSerializer
from apps.reference.serializers import CatalogueCodeField
from apps.users.serializers import StrictSerializer
from apps.users.validators import clean_model_values, traveler_data

from .models import (
    Compra,
    HistorialBusqueda,
    Reserva,
    TipoTrayecto,
    Tiquete,
    Viajero,
)


class ViajeroInputSerializer(StrictSerializer):
    documento = serializers.CharField(max_length=30)
    tipo_documento = CatalogueCodeField(
        "document_type", max_length=20, default="CC", required=False
    )
    nombres = serializers.CharField(max_length=80)
    apellidos = serializers.CharField(max_length=80)
    fecha_nacimiento = serializers.DateField()
    genero = CatalogueCodeField("gender", max_length=20, default="OTRO", required=False)
    telefono = serializers.CharField(trim_whitespace=False, max_length=30)
    correo = serializers.EmailField(max_length=254)
    nombre_contacto = serializers.CharField(max_length=100)
    telefono_contacto = serializers.CharField(trim_whitespace=False, max_length=30)

    def validate(self, attrs):
        try:
            return clean_model_values(Viajero, traveler_data(attrs))
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.message_dict) from None


class ViajeroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Viajero
        fields = [
            "id",
            "documento",
            "tipo_documento",
            "nombres",
            "apellidos",
            "fecha_nacimiento",
            "genero",
            "telefono",
            "correo",
            "nombre_contacto",
            "telefono_contacto",
        ]


class CrearReservaSerializer(StrictSerializer):
    vuelo_id = serializers.IntegerField(min_value=1)
    clase = serializers.ChoiceField(choices=ClaseTiquete.choices, default=ClaseTiquete.ECONOMICA)
    tipo_trayecto = serializers.ChoiceField(
        choices=TipoTrayecto.choices, default=TipoTrayecto.UNICO
    )
    vuelo_regreso_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    viajeros = ViajeroInputSerializer(many=True)

    def validate_viajeros(self, value):
        if not (1 <= len(value) <= 5):
            raise serializers.ValidationError("La cantidad de viajeros debe estar entre 1 y 5.")
        return value


class ReservaDetailSerializer(serializers.ModelSerializer):
    vuelo = VueloListSerializer(read_only=True)
    vuelo_regreso = VueloListSerializer(read_only=True)
    viajeros = serializers.SerializerMethodField()

    class Meta:
        model = Reserva
        fields = [
            "id",
            "vuelo",
            "vuelo_regreso",
            "tipo_trayecto",
            "clase",
            "limite_vigencia",
            "estado",
            "creada_en",
            "viajeros",
        ]

    @extend_schema_field(ViajeroSerializer(many=True))
    def get_viajeros(self, obj):
        rvs = obj.viajeros_reserva.select_related("viajero")
        return [ViajeroSerializer(rv.viajero).data for rv in rvs]


class ComprarTiquetesSerializer(StrictSerializer):
    accepted_total = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=0)
    vuelo_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    clase = serializers.ChoiceField(
        choices=ClaseTiquete.choices, default=ClaseTiquete.ECONOMICA, required=False
    )
    tipo_trayecto = serializers.ChoiceField(
        choices=TipoTrayecto.choices, default=TipoTrayecto.UNICO, required=False
    )
    vuelo_regreso_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    reserva_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    viajeros = ViajeroInputSerializer(many=True, required=False)

    def validate(self, attrs):
        reserva_id = attrs.get("reserva_id")
        if reserva_id:
            forbidden = set(self.initial_data) & {
                "vuelo_id",
                "vuelo_regreso_id",
                "clase",
                "tipo_trayecto",
                "viajeros",
            }
            if forbidden:
                raise serializers.ValidationError(
                    {field: "La conversión usa los datos de la reserva." for field in forbidden}
                )
            return {
                key: value
                for key, value in attrs.items()
                if key in {"reserva_id", "accepted_total"}
            }
        viajeros = attrs.get("viajeros")
        vuelo_id = attrs.get("vuelo_id")

        if not reserva_id:
            if "clase" not in self.initial_data:
                raise serializers.ValidationError(
                    {"clase": "Selecciona la clase para la compra directa."}
                )
            if not vuelo_id:
                raise serializers.ValidationError(
                    "Debes indicar un vuelo_id si no proporcionas una reserva_id."
                )
            if not viajeros or not (1 <= len(viajeros) <= 5):
                raise serializers.ValidationError(
                    "Debes indicar entre 1 y 5 viajeros para la compra directa."
                )
        return attrs


class TiqueteSerializer(serializers.ModelSerializer):
    purchase_id = serializers.IntegerField(source="compra_id", read_only=True)
    locator = serializers.CharField(source="compra.localizador", read_only=True)
    vuelo = VueloListSerializer(read_only=True)
    viajero = ViajeroSerializer(read_only=True)
    silla = SillaSerializer(read_only=True)

    class Meta:
        model = Tiquete
        fields = [
            "id",
            "codigo_tiquete",
            "purchase_id",
            "locator",
            "vuelo",
            "viajero",
            "silla",
            "clase",
            "precio_pagado",
            "numero_cambios_silla",
            "estado_checkin",
            "fecha_checkin",
            "estado",
        ]


class CompraDetailSerializer(serializers.ModelSerializer):
    pending_resolutions = serializers.SerializerMethodField()

    def get_pending_resolutions(self, obj) -> list[int]:
        return list(obj.cancellations.filter(status="PENDING").values_list("pk", flat=True))

    currency = serializers.CharField(default="COP", read_only=True)
    tiquetes = TiqueteSerializer(many=True, read_only=True)

    class Meta:
        model = Compra
        fields = [
            "id",
            "localizador",
            "disrupted",
            "pending_resolutions",
            "valor_pagado",
            "currency",
            "tipo_trayecto",
            "estado",
            "fecha_compra",
            "fecha_cancelacion",
            "tiquetes",
        ]


class CambiarSillaSerializer(serializers.Serializer):
    nueva_silla_id = serializers.IntegerField(min_value=1)


class HistorialBusquedaSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistorialBusqueda
        fields = [
            "id",
            "origen",
            "destino",
            "tipo_trayecto",
            "fecha_salida",
            "fecha_regreso",
            "pasajeros",
            "clase",
            "creado_en",
        ]

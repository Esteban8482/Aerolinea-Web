from rest_framework import serializers

from apps.flights.models import ClaseTiquete
from apps.sales.models import TipoTrayecto

from .constants import DESTINATIONS, INTENTS, STATUSES


class StrictSerializer(serializers.Serializer):
    def to_internal_value(self, data):
        if not isinstance(data, dict) or set(data) - set(self.fields):
            raise serializers.ValidationError(
                {"non_field_errors": ["Solicitud no válida: revisa los campos."]}
            )
        return super().to_internal_value(data)


class MessageRequestSerializer(StrictSerializer):
    message = serializers.CharField(max_length=500, required=False, allow_blank=False)
    selection_id = serializers.CharField(max_length=64, required=False, allow_blank=False)

    def validate(self, attrs):
        if len(attrs) != 1:
            raise serializers.ValidationError("Envía un mensaje o una selección, exclusivamente.")
        return attrs


class ResetRequestSerializer(StrictSerializer):
    pass


class CriteriaSerializer(serializers.Serializer):
    origen_id = serializers.IntegerField(allow_null=True)
    destino_id = serializers.IntegerField(allow_null=True)
    fecha_salida = serializers.DateField(allow_null=True)
    fecha_regreso = serializers.DateField(allow_null=True)
    tipo_trayecto = serializers.ChoiceField(choices=TipoTrayecto.choices, allow_null=True)
    pasajeros = serializers.IntegerField(min_value=1, max_value=5, allow_null=True)
    clase = serializers.ChoiceField(choices=ClaseTiquete.choices, allow_null=True)


class SuggestionSerializer(serializers.Serializer):
    label = serializers.CharField(max_length=100)
    selection_id = serializers.CharField(max_length=64)


class SearchParametersSerializer(CriteriaSerializer):
    def get_fields(self):
        fields = super().get_fields()
        for field in fields.values():
            field.required = False
        return fields


class ActionSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=["navigate"])
    destination = serializers.ChoiceField(choices=DESTINATIONS)
    label = serializers.CharField(max_length=100)
    parameters = SearchParametersSerializer()


class ChatResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    intent = serializers.ChoiceField(choices=INTENTS)
    status = serializers.ChoiceField(choices=STATUSES)
    criteria = CriteriaSerializer()
    suggestions = SuggestionSerializer(many=True)
    action = ActionSerializer(allow_null=True)

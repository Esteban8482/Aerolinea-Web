from rest_framework import serializers

from apps.reference.serializers import CatalogueCodeField

from .models import User
from .serializers import StrictSerializer
from .validators import document_id, personal_name, phone_number


class AdministratorCreateSerializer(StrictSerializer):
    def validate_phone(self, value):
        return phone_number(value, optional=True)

    def validate_first_name(self, value):
        return personal_name(value, optional=True)

    def validate_last_name(self, value):
        return personal_name(value, optional=True)

    def validate_document_number(self, value):
        return document_id(value, optional=True)

    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    document_number = serializers.CharField(
        max_length=20, required=False, allow_blank=True, default=""
    )
    phone = serializers.CharField(
        trim_whitespace=False, max_length=30, required=False, allow_blank=True, default=""
    )

    def validate_email(self, value):
        return value.strip().lower()


class AdministratorSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(choices=User.Role.values, read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "document_type",
            "document_number",
            "phone",
            "is_active",
            "role",
        ]
        read_only_fields = fields


class AdministratorCreatedSerializer(AdministratorSerializer):
    delivery = serializers.ChoiceField(choices=["pending"], read_only=True)

    class Meta(AdministratorSerializer.Meta):
        fields = AdministratorSerializer.Meta.fields + ["delivery"]


class RootPasswordSerializer(StrictSerializer):
    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirmation = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirmation"]:
            raise serializers.ValidationError(
                {"password_confirmation": ["Las contraseñas no coinciden."]}
            )
        return attrs


class RootPasswordResultSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["password_changed"])


class AdministratorPasswordChangeSerializer(StrictSerializer):
    admin_id = serializers.IntegerField(required=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirmation = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirmation"]:
            raise serializers.ValidationError(
                {"password_confirmation": ["Las contraseñas no coinciden."]}
            )
        return attrs


class AdministratorUpdateSerializer(StrictSerializer):
    def validate_phone(self, value):
        return phone_number(value, optional=True)

    def validate_first_name(self, value):
        return personal_name(value, optional=False)

    def validate_last_name(self, value):
        return personal_name(value, optional=False)

    def validate_document_number(self, value):
        return document_id(value, optional=False)

    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    document_type = CatalogueCodeField(
        "document_type", max_length=20, required=False, allow_blank=True
    )
    document_number = serializers.CharField(max_length=20, required=False)
    phone = serializers.CharField(
        trim_whitespace=False, max_length=30, required=False, allow_blank=True
    )

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("Indica al menos un dato para actualizar.")
        return attrs


class AdministratorStatusSerializer(StrictSerializer):
    confirmed = serializers.BooleanField()

    def validate_confirmed(self, value):
        if not value:
            raise serializers.ValidationError("Confirma expresamente el cambio de estado.")
        return value


class AdministratorQuerySerializer(StrictSerializer):
    q = serializers.CharField(max_length=150, required=False, allow_blank=True)
    active = serializers.ChoiceField(choices=["true", "false", "all"], default="all")
    page = serializers.IntegerField(min_value=1, required=False)

from collections.abc import Mapping

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from apps.reference.models import Locality
from apps.reference.serializers import CatalogueCodeField

from .images import sanitize_profile_image
from .models import User
from .password_check import validate_account_password
from .policy import current_registration_policy
from .validators import birth_date, clean_text, document_id, personal_name, phone_number

DISPOSABLE_EMAIL_DOMAINS = {
    "mailinator.com",
    "tempmail.com",
    "10minutemail.com",
    "guerrillamail.com",
    "yopmail.com",
    "trashmail.com",
    "temp-mail.org",
    "sharklasers.com",
    "guerrillamail.net",
    "dispostable.com",
}


class StrictSerializer(serializers.Serializer):
    def to_internal_value(self, data):
        if not isinstance(data, Mapping):
            return super().to_internal_value(data)
        personal_fields = {
            "first_name",
            "last_name",
            "document_number",
            "phone",
            "nombres",
            "apellidos",
            "documento",
            "telefono",
            "nombre_contacto",
            "telefono_contacto",
            "cardholder_first_name",
            "cardholder_last_name",
            "titular",
        }
        for key in set(data) & personal_fields:
            if isinstance(data[key], str):
                try:
                    clean_text(data[key], optional=True)
                except DjangoValidationError as exc:
                    raise serializers.ValidationError({key: exc.messages}) from None
        unexpected = set(data) - set(self.fields)
        if unexpected:
            raise serializers.ValidationError(
                {field: ["Este campo no está admitido."] for field in sorted(unexpected)}
            )
        return super().to_internal_value(data)


class RegistrationSerializer(StrictSerializer):
    email = serializers.EmailField(max_length=254)
    username = serializers.CharField(max_length=40)
    first_name = serializers.CharField(validators=[personal_name], max_length=150)
    last_name = serializers.CharField(validators=[personal_name], max_length=150)
    document_number = serializers.CharField(validators=[document_id], max_length=20)
    document_type = CatalogueCodeField("document_type", max_length=20)
    birth_date = serializers.DateField()
    birth_place = serializers.CharField(read_only=True)
    birth_city_id = serializers.PrimaryKeyRelatedField(
        source="birth_city", queryset=Locality.objects.filter(active=True, country__active=True)
    )
    gender = CatalogueCodeField("gender", max_length=20)
    phone = serializers.CharField(
        trim_whitespace=False, max_length=30, required=False, allow_blank=True, default=""
    )
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    accepts_data_policy = serializers.BooleanField()
    policy_reference = serializers.CharField(max_length=200)
    policy_version = serializers.CharField(max_length=100)
    image = serializers.FileField(required=False, write_only=True)

    MIN_AGE_YEARS = 18
    MAX_AGE_YEARS = 120

    def validate_birth_date(self, value):
        return birth_date(value, minimum=18)

    def validate_phone(self, value):
        return phone_number(value, optional=True)

    def validate_document_number(self, value):
        return document_id(value)

    def validate_email(self, value):
        value = value.strip().lower()
        domain = value.rsplit("@", 1)[-1]
        if domain in DISPOSABLE_EMAIL_DOMAINS:
            raise serializers.ValidationError("No se admiten correos temporales o desechables.")
        return value

    def validate_accepts_data_policy(self, value):
        if not value:
            raise serializers.ValidationError("Debes aceptar la política de tratamiento de datos.")
        return value

    def validate_policy_reference(self, value):
        if value != current_registration_policy()["reference"]:
            raise serializers.ValidationError(
                "Consulta y acepta la versión vigente de la política."
            )
        return value

    def validate_policy_version(self, value):
        if value != current_registration_policy()["version"]:
            raise serializers.ValidationError(
                "Consulta y acepta la versión vigente de la política."
            )
        return value

    def validate_image(self, value):
        return sanitize_profile_image(value)

    def validate(self, attrs):
        if "birth_city" in attrs:
            place = attrs["birth_city"]
            if place.subdivision_id and not place.subdivision.active:
                raise serializers.ValidationError(
                    {"birth_city_id": "La división territorial no está activa."}
                )
            attrs["birth_place"] = place.label
        profile = {
            k: v
            for k, v in attrs.items()
            if k
            not in {
                "password",
                "phone",
                "accepts_data_policy",
                "policy_reference",
                "policy_version",
                "image",
            }
        }
        try:
            validate_account_password(attrs["password"], user=User(**profile))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": exc.messages}) from None
        return attrs


class VerificationSerializer(StrictSerializer):
    token = serializers.CharField(max_length=2048, write_only=True, trim_whitespace=False)


class RegistrationResultSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["unverified"])
    delivery = serializers.ChoiceField(choices=["pending"])


class VerificationResultSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["verified"])


class CsrfSerializer(serializers.Serializer):
    csrf_token = serializers.CharField()


class PolicySerializer(serializers.Serializer):
    reference = serializers.CharField()
    version = serializers.CharField()
    url = serializers.URLField()
    is_test_document = serializers.BooleanField()


class ResendSerializer(StrictSerializer):
    email = serializers.EmailField(max_length=254)

    def validate_email(self, value):
        return value.strip().lower()


class ResendResultSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["requested"])


class RegistrationErrorSerializer(serializers.Serializer):
    code = serializers.CharField()
    message = serializers.CharField()
    details = serializers.DictField()


class ProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField(allow_null=True)
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    document_number = serializers.CharField()
    document_type = serializers.CharField()
    birth_date = serializers.DateField(allow_null=True)
    birth_place = serializers.CharField()
    phone = serializers.CharField(trim_whitespace=False, allow_blank=True)
    gender = serializers.CharField()
    role = serializers.CharField()
    is_email_verified = serializers.BooleanField()
    wallet_balance = serializers.CharField(allow_null=True)
    birth_city_id = serializers.IntegerField(allow_null=True)
    news_subscribed = serializers.BooleanField()
    suscrito_noticias_en = serializers.DateTimeField(allow_null=True)
    has_profile_image = serializers.BooleanField()
    profile_complete = serializers.BooleanField()


class ProfileUpdateSerializer(StrictSerializer):
    def validate_phone(self, value):
        return phone_number(value, optional=True)

    def validate_document_number(self, value):
        return document_id(value)

    username = serializers.CharField(max_length=40, required=False)
    first_name = serializers.CharField(validators=[personal_name], max_length=150, required=False)
    last_name = serializers.CharField(validators=[personal_name], max_length=150, required=False)
    document_number = serializers.CharField(validators=[document_id], max_length=20, required=False)
    document_type = CatalogueCodeField("document_type", max_length=20, required=False)
    birth_date = serializers.DateField(required=False)
    birth_city_id = serializers.PrimaryKeyRelatedField(
        source="birth_city",
        queryset=Locality.objects.filter(active=True, country__active=True),
        required=False,
    )
    gender = CatalogueCodeField("gender", max_length=20, required=False)
    phone = serializers.CharField(
        trim_whitespace=False, max_length=30, required=False, allow_blank=True
    )
    news_subscribed = serializers.BooleanField(required=False)
    image = serializers.FileField(required=False, write_only=True)

    MIN_AGE_YEARS = 18
    MAX_AGE_YEARS = 120

    def validate_birth_date(self, value):
        return birth_date(value, minimum=18)

    def validate_image(self, value):
        return sanitize_profile_image(value)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("Indica al menos un dato para actualizar.")
        if "birth_city" in attrs:
            place = attrs["birth_city"]
            if place.subdivision_id and not place.subdivision.active:
                raise serializers.ValidationError(
                    {"birth_city_id": "La división territorial no está activa."}
                )
            attrs["birth_place"] = place.label
        return attrs

"""Telephone format is identical at every account write boundary."""

import pytest

from apps.users.administration_serializers import (
    AdministratorCreateSerializer,
    AdministratorUpdateSerializer,
)
from apps.users.serializers import ProfileUpdateSerializer, RegistrationSerializer
from apps.users.validators import phone_number


@pytest.mark.parametrize(
    "serializer_class",
    [
        RegistrationSerializer,
        ProfileUpdateSerializer,
        AdministratorCreateSerializer,
        AdministratorUpdateSerializer,
    ],
)
@pytest.mark.parametrize(
    "value",
    [
        "123456789",
        "12345678901",
        "+573001234567",
        "300 123 4567",
        "300-123-4567",
        "300123ABCD",
        " 3001234567",
        "3001234567 ",
        "٣٠٠١٢٣٤٥٦٧",
    ],
)
def test_all_account_serializers_reject_non_ascii_or_non_ten_digit_phone(serializer_class, value):
    serializer = serializer_class(data={"phone": value})
    assert not serializer.is_valid()
    assert "phone" in serializer.errors


@pytest.mark.parametrize(
    "serializer_class", [ProfileUpdateSerializer, AdministratorUpdateSerializer]
)
@pytest.mark.parametrize("value", ["", "0001234567", "3001234567"])
def test_optional_account_phone_preserves_empty_and_leading_zeroes(serializer_class, value):
    serializer = serializer_class(data={"phone": value})
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["phone"] == value
    assert phone_number(value, optional=True) == value

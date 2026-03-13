from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User


# ── JWT ─────────────────────────────────────────────────────────


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Adds custom claims (role, agency) to the JWT so the frontend
    can derive permissions without an extra /me call.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["agency_id"] = user.agency_id
        token["agency_name"] = (
            user.agency.name if user.agency else None
        )
        return token


# ── User read / update ──────────────────────────────────────────


class AgencyNestedSerializer(serializers.Serializer):
    """Lightweight read-only representation of an agency."""

    id = serializers.IntegerField()
    code = serializers.CharField()
    name = serializers.CharField()
    abbreviation = serializers.CharField()


class UserSerializer(serializers.ModelSerializer):
    agency = AgencyNestedSerializer(read_only=True)
    agency_id = serializers.PrimaryKeyRelatedField(
        queryset=None,  # set dynamically below
        source="agency",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "agency",
            "agency_id",
            "phone",
            "designation",
            "is_active",
        ]
        read_only_fields = ["id", "username", "role", "is_active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Lazy import to avoid circular dependency at module load time
        from apps.dimensions.models import DimAgency

        self.fields["agency_id"].queryset = DimAgency.objects.all()


# ── User creation (admin-only) ──────────────────────────────────


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    agency_id = serializers.PrimaryKeyRelatedField(
        queryset=None,
        source="agency",
        required=False,
        allow_null=True,
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "agency_id",
            "phone",
            "designation",
            "is_active",
            "password",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.dimensions.models import DimAgency

        self.fields["agency_id"].queryset = DimAgency.objects.all()

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

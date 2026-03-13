from rest_framework import serializers

from apps.dimensions.models import (
    DimAgency,
    DimAssetType,
    DimMLClassification,
    DimMonth,
    DimPredicateOffence,
    DimRiskCategory,
    DimSanctionType,
    DimSector,
)


class DimBaseSerializer(serializers.ModelSerializer):
    """Abstract base serializer for all dimension models."""

    class Meta:
        fields = ["id", "code", "name", "is_active", "sort_order"]


class DimMonthSerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimMonth
        fields = DimBaseSerializer.Meta.fields + [
            "year",
            "month",
            "quarter",
            "is_locked",
            "submission_deadline",
        ]


class DimAgencySerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimAgency
        fields = DimBaseSerializer.Meta.fields + [
            "abbreviation",
            "agency_type",
            "parent_ministry",
            "contact_email",
        ]


class DimSectorSerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimSector
        fields = DimBaseSerializer.Meta.fields + ["description"]


class DimPredicateOffenceSerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimPredicateOffence
        fields = DimBaseSerializer.Meta.fields + ["fatf_category", "description"]


class DimMLClassificationSerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimMLClassification
        fields = DimBaseSerializer.Meta.fields + ["description"]


class DimSanctionTypeSerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimSanctionType
        fields = DimBaseSerializer.Meta.fields + ["description"]


class DimAssetTypeSerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimAssetType
        fields = DimBaseSerializer.Meta.fields + ["description"]


class DimRiskCategorySerializer(DimBaseSerializer):
    class Meta(DimBaseSerializer.Meta):
        model = DimRiskCategory
        fields = DimBaseSerializer.Meta.fields + ["risk_level", "description"]

"""Read-only serializers for fact tables."""
from rest_framework import serializers
from .models import FactMLEnforcement, FactSTRStatistics, FactAssetRecovery


class FactMLEnforcementSerializer(serializers.ModelSerializer):
    agency_code = serializers.CharField(source="agency.code")
    agency_name = serializers.CharField(source="agency.name")
    month_code = serializers.CharField(source="reporting_month.code")
    sector_code = serializers.CharField(source="sector.code")
    sector_name = serializers.CharField(source="sector.name")
    predicate_offence_code = serializers.CharField(source="predicate_offence.code")
    ml_classification_code = serializers.CharField(source="ml_classification.code")

    class Meta:
        model = FactMLEnforcement
        fields = [
            "id", "agency_code", "agency_name", "month_code",
            "sector_code", "sector_name", "predicate_offence_code",
            "ml_classification_code", "version",
            "investigations_opened", "investigations_closed",
            "prosecutions_initiated", "prosecutions_completed",
            "convictions", "acquittals", "cases_pending",
            "sanctions_applied", "total_fines_ngn", "loaded_at",
        ]


class FactSTRStatisticsSerializer(serializers.ModelSerializer):
    agency_code = serializers.CharField(source="agency.code")
    agency_name = serializers.CharField(source="agency.name")
    month_code = serializers.CharField(source="reporting_month.code")
    sector_code = serializers.CharField(source="sector.code")
    sector_name = serializers.CharField(source="sector.name")
    risk_category_code = serializers.CharField(source="risk_category.code")

    class Meta:
        model = FactSTRStatistics
        fields = [
            "id", "agency_code", "agency_name", "month_code",
            "sector_code", "sector_name", "risk_category_code", "version",
            "strs_received", "strs_analyzed",
            "strs_disseminated_lea", "strs_disseminated_fiu",
            "intelligence_reports_produced", "feedback_to_reporters",
            "average_analysis_days", "loaded_at",
        ]


class FactAssetRecoverySerializer(serializers.ModelSerializer):
    agency_code = serializers.CharField(source="agency.code")
    agency_name = serializers.CharField(source="agency.name")
    month_code = serializers.CharField(source="reporting_month.code")
    predicate_offence_code = serializers.CharField(source="predicate_offence.code")
    asset_type_code = serializers.CharField(source="asset_type.code")
    asset_type_name = serializers.CharField(source="asset_type.name")

    class Meta:
        model = FactAssetRecovery
        fields = [
            "id", "agency_code", "agency_name", "month_code",
            "predicate_offence_code", "asset_type_code", "asset_type_name",
            "version",
            "assets_frozen_count", "assets_frozen_value_ngn",
            "assets_seized_count", "assets_seized_value_ngn",
            "assets_confiscated_count", "assets_confiscated_value_ngn",
            "assets_returned_count", "assets_returned_value_ngn",
            "loaded_at",
        ]

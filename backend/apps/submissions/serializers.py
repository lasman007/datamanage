"""Submission and staging serializers."""
from rest_framework import serializers
from apps.dimensions.models import DimMonth
from .models import (
    Submission,
    StagingMLEnforcement, StagingSTRStatistics, StagingAssetRecovery,
    StagingRegisteredEntities, StagingInspections, StagingInfractions,
    StagingSanctions, StagingUnlicensedEntities, StagingOutreachTraining,
    StagingFitProperTests, StagingSupervisoryInfoExchange,
)


# ── Nested read-only serializers ─────────────────────────────────

class _AgencyBriefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    code = serializers.CharField()
    name = serializers.CharField()
    abbreviation = serializers.CharField()


class _MonthBriefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    code = serializers.CharField()
    name = serializers.CharField()


class _UserBriefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()


# ── Submission serializers ───────────────────────────────────────

class SubmissionListSerializer(serializers.ModelSerializer):
    agency = _AgencyBriefSerializer(read_only=True)
    reporting_month = _MonthBriefSerializer(read_only=True)
    submitted_by = _UserBriefSerializer(read_only=True)
    reviewed_by = _UserBriefSerializer(read_only=True)

    class Meta:
        model = Submission
        fields = [
            "id", "agency", "reporting_month", "fact_type", "status",
            "version", "data_source", "submitted_by", "submitted_at",
            "reviewed_by", "reviewed_at", "review_notes", "row_count",
            "validation_passed", "created_at", "updated_at",
        ]
        read_only_fields = fields


class SubmissionCreateSerializer(serializers.ModelSerializer):
    reporting_month_id = serializers.IntegerField()

    class Meta:
        model = Submission
        fields = ["reporting_month_id", "fact_type", "data_source"]

    def validate_reporting_month_id(self, value):
        try:
            month = DimMonth.objects.get(pk=value)
        except DimMonth.DoesNotExist:
            raise serializers.ValidationError("Reporting month not found.")
        if month.is_locked:
            raise serializers.ValidationError(
                f"Reporting period {month.code} is locked."
            )
        return value

    def validate(self, attrs):
        user = self.context["request"].user
        agency = user.agency
        if not agency:
            raise serializers.ValidationError("User has no agency assigned.")
        exists = Submission.objects.filter(
            agency=agency,
            reporting_month_id=attrs["reporting_month_id"],
            fact_type=attrs["fact_type"],
            status="draft",
        ).exists()
        if exists:
            raise serializers.ValidationError(
                "A draft submission already exists for this agency/month/fact type."
            )
        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        latest = Submission.objects.filter(
            agency=user.agency,
            reporting_month_id=validated_data["reporting_month_id"],
            fact_type=validated_data["fact_type"],
        ).order_by("-version").first()
        version = (latest.version + 1) if latest else 1
        submission = Submission.objects.create(
            agency=user.agency,
            reporting_month_id=validated_data["reporting_month_id"],
            fact_type=validated_data["fact_type"],
            data_source=validated_data.get("data_source", "manual"),
            version=version,
        )
        return submission

    def to_representation(self, instance):
        return SubmissionListSerializer(instance, context=self.context).data


# ── Existing staging serializers ─────────────────────────────────

class StagingMLEnforcementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingMLEnforcement
        fields = [
            "id", "submission", "row_number",
            "sector_code", "predicate_offence_code", "ml_classification_code",
            "investigations_opened", "investigations_closed",
            "prosecutions_initiated", "prosecutions_completed",
            "convictions", "acquittals", "cases_pending",
            "sanctions_applied", "total_fines_ngn", "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingSTRStatisticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingSTRStatistics
        fields = [
            "id", "submission", "row_number",
            "sector_code", "risk_category_code",
            "strs_received", "strs_analyzed",
            "strs_disseminated_lea", "strs_disseminated_fiu",
            "intelligence_reports_produced", "feedback_to_reporters",
            "average_analysis_days", "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingAssetRecoverySerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingAssetRecovery
        fields = [
            "id", "submission", "row_number",
            "predicate_offence_code", "asset_type_code",
            "assets_frozen_count", "assets_frozen_value_ngn",
            "assets_seized_count", "assets_seized_value_ngn",
            "assets_confiscated_count", "assets_confiscated_value_ngn",
            "assets_returned_count", "assets_returned_value_ngn",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


# ── Supervisory staging serializers ──────────────────────────────

class StagingRegisteredEntitiesSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingRegisteredEntities
        fields = [
            "id", "submission", "row_number", "sector_code",
            "total_registered_entities",
            "high_risk_entities", "medium_risk_entities", "low_risk_entities",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingInspectionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingInspections
        fields = [
            "id", "submission", "row_number",
            "sector_code", "inspection_type",
            "high_risk_entities_inspected",
            "medium_risk_entities_inspected",
            "low_risk_entities_inspected",
            "total_entities_inspected",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingInfractionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingInfractions
        fields = [
            "id", "submission", "row_number",
            "sector_code", "infraction_category_code",
            "infractions_count", "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingSanctionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingSanctions
        fields = [
            "id", "submission", "row_number",
            "sector_code", "sanction_type_code",
            "sanctions_count", "total_monetary_amount",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingUnlicensedEntitiesSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingUnlicensedEntities
        fields = [
            "id", "submission", "row_number", "sector_code",
            "unlicensed_entities_detected",
            "cases_escalated_to_lea",
            "ongoing_prosecution_cases",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingOutreachTrainingSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingOutreachTraining
        fields = [
            "id", "submission", "row_number",
            "sector_code", "training_type",
            "training_sessions_conducted", "total_participants",
            "high_risk_entities_participants",
            "medium_risk_entities_participants",
            "low_risk_entities_participants",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingFitProperTestsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingFitProperTests
        fields = [
            "id", "submission", "row_number",
            "request_type",
            "requests_received", "requests_responded", "pending_requests",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


class StagingSupervisoryInfoExchangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = StagingSupervisoryInfoExchange
        fields = [
            "id", "submission", "row_number",
            "jurisdiction_type",
            "requests_sent", "requests_received", "requests_responded",
            "validation_errors",
        ]
        read_only_fields = ["id", "submission", "validation_errors"]


# ── Registries ───────────────────────────────────────────────────

STAGING_SERIALIZERS = {
    "ml_enforcement": StagingMLEnforcementSerializer,
    "str_statistics": StagingSTRStatisticsSerializer,
    "asset_recovery": StagingAssetRecoverySerializer,
    "supervisory_statistics": StagingRegisteredEntitiesSerializer,  # default sub-table
}

SUPERVISORY_SERIALIZERS = {
    "registered_entities": StagingRegisteredEntitiesSerializer,
    "inspections": StagingInspectionsSerializer,
    "infractions": StagingInfractionsSerializer,
    "sanctions": StagingSanctionsSerializer,
    "unlicensed_entities": StagingUnlicensedEntitiesSerializer,
    "outreach_training": StagingOutreachTrainingSerializer,
    "fit_proper_tests": StagingFitProperTestsSerializer,
    "info_exchange": StagingSupervisoryInfoExchangeSerializer,
}

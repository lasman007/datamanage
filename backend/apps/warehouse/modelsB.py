"""Fact tables (star schema) for the data warehouse."""
from django.db import models


class FactBase(models.Model):
    """Abstract base for all fact tables."""

    submission = models.ForeignKey(
        "submissions.Submission",
        on_delete=models.CASCADE,
        related_name="%(class)s_facts",
    )
    agency = models.ForeignKey(
        "dimensions.DimAgency", on_delete=models.PROTECT
    )
    reporting_month = models.ForeignKey(
        "dimensions.DimMonth", on_delete=models.PROTECT
    )
    version = models.PositiveIntegerField(default=1)
    loaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class FactMLEnforcement(FactBase):
    """Fact table: ML investigations, prosecutions, convictions."""

    sector = models.ForeignKey(
        "dimensions.DimSector", on_delete=models.PROTECT
    )
    predicate_offence = models.ForeignKey(
        "dimensions.DimPredicateOffence", on_delete=models.PROTECT
    )
    ml_classification = models.ForeignKey(
        "dimensions.DimMLClassification", on_delete=models.PROTECT
    )
    investigations_opened = models.IntegerField(default=0)
    investigations_closed = models.IntegerField(default=0)
    prosecutions_initiated = models.IntegerField(default=0)
    prosecutions_completed = models.IntegerField(default=0)
    convictions = models.IntegerField(default=0)
    acquittals = models.IntegerField(default=0)
    cases_pending = models.IntegerField(default=0)
    sanctions_applied = models.IntegerField(default=0)
    total_fines_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)

    class Meta:
        db_table = "fact_ml_enforcement"


class FactSTRStatistics(FactBase):
    """Fact table: STR received, analyzed, disseminated."""

    sector = models.ForeignKey(
        "dimensions.DimSector", on_delete=models.PROTECT
    )
    risk_category = models.ForeignKey(
        "dimensions.DimRiskCategory", on_delete=models.PROTECT
    )
    strs_received = models.IntegerField(default=0)
    strs_analyzed = models.IntegerField(default=0)
    strs_disseminated_lea = models.IntegerField(default=0)
    strs_disseminated_fiu = models.IntegerField(default=0)
    intelligence_reports_produced = models.IntegerField(default=0)
    feedback_to_reporters = models.IntegerField(default=0)
    average_analysis_days = models.DecimalField(
        max_digits=8, decimal_places=2, default=0
    )

    class Meta:
        db_table = "fact_str_statistics"


class FactAssetRecovery(FactBase):
    """Fact table: Assets frozen, seized, confiscated, returned."""

    predicate_offence = models.ForeignKey(
        "dimensions.DimPredicateOffence", on_delete=models.PROTECT
    )
    asset_type = models.ForeignKey(
        "dimensions.DimAssetType", on_delete=models.PROTECT
    )
    assets_frozen_count = models.IntegerField(default=0)
    assets_frozen_value_ngn = models.DecimalField(
        max_digits=18, decimal_places=2, default=0
    )
    assets_seized_count = models.IntegerField(default=0)
    assets_seized_value_ngn = models.DecimalField(
        max_digits=18, decimal_places=2, default=0
    )
    assets_confiscated_count = models.IntegerField(default=0)
    assets_confiscated_value_ngn = models.DecimalField(
        max_digits=18, decimal_places=2, default=0
    )
    assets_returned_count = models.IntegerField(default=0)
    assets_returned_value_ngn = models.DecimalField(
        max_digits=18, decimal_places=2, default=0
    )

    class Meta:
        db_table = "fact_asset_recovery"

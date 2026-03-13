"""Fact tables (star schema) for the data warehouse."""
from django.db import models


class FactBase(models.Model):
    """Abstract base for all fact tables."""
    submission = models.ForeignKey(
        "submissions.Submission",
        on_delete=models.CASCADE,
        related_name="%(class)s_facts",
    )
    agency = models.ForeignKey("dimensions.DimAgency", on_delete=models.PROTECT)
    reporting_month = models.ForeignKey("dimensions.DimMonth", on_delete=models.PROTECT)
    version = models.PositiveIntegerField(default=1)
    loaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


# ── Existing fact tables ─────────────────────────────────────────

class FactMLEnforcement(FactBase):
    sector = models.ForeignKey("dimensions.DimSector", on_delete=models.PROTECT)
    predicate_offence = models.ForeignKey("dimensions.DimPredicateOffence", on_delete=models.PROTECT)
    ml_classification = models.ForeignKey("dimensions.DimMLClassification", on_delete=models.PROTECT)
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
    sector = models.ForeignKey("dimensions.DimSector", on_delete=models.PROTECT)
    risk_category = models.ForeignKey("dimensions.DimRiskCategory", on_delete=models.PROTECT)
    strs_received = models.IntegerField(default=0)
    strs_analyzed = models.IntegerField(default=0)
    strs_disseminated_lea = models.IntegerField(default=0)
    strs_disseminated_fiu = models.IntegerField(default=0)
    intelligence_reports_produced = models.IntegerField(default=0)
    feedback_to_reporters = models.IntegerField(default=0)
    average_analysis_days = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    class Meta:
        db_table = "fact_str_statistics"


class FactAssetRecovery(FactBase):
    predicate_offence = models.ForeignKey("dimensions.DimPredicateOffence", on_delete=models.PROTECT)
    asset_type = models.ForeignKey("dimensions.DimAssetType", on_delete=models.PROTECT)
    assets_frozen_count = models.IntegerField(default=0)
    assets_frozen_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    assets_seized_count = models.IntegerField(default=0)
    assets_seized_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    assets_confiscated_count = models.IntegerField(default=0)
    assets_confiscated_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    assets_returned_count = models.IntegerField(default=0)
    assets_returned_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)

    class Meta:
        db_table = "fact_asset_recovery"


# ── Supervisory fact tables ───────────────────────────────────────

class FactRegisteredEntities(FactBase):
    sector = models.ForeignKey("dimensions.DimSector", on_delete=models.PROTECT)
    total_registered_entities = models.IntegerField(default=0)
    high_risk_entities = models.IntegerField(default=0)
    medium_risk_entities = models.IntegerField(default=0)
    low_risk_entities = models.IntegerField(default=0)

    class Meta:
        db_table = "fact_registered_entities"


class FactInspections(FactBase):
    INSPECTION_TYPE_CHOICES = [
        ("onsite", "Onsite"),
        ("offsite", "Offsite"),
    ]
    sector = models.ForeignKey("dimensions.DimSector", on_delete=models.PROTECT)
    inspection_type = models.CharField(max_length=10, choices=INSPECTION_TYPE_CHOICES)
    high_risk_entities_inspected = models.IntegerField(default=0)
    medium_risk_entities_inspected = models.IntegerField(default=0)
    low_risk_entities_inspected = models.IntegerField(default=0)
    total_entities_inspected = models.IntegerField(default=0)

    class Meta:
        db_table = "fact_inspections"


class FactInfractions(FactBase):
    sector = models.ForeignKey("dimensions.DimSector", on_delete=models.PROTECT)
    infraction_category = models.ForeignKey(
        "dimensions.DimInfractionCategory", on_delete=models.PROTECT
    )
    infractions_count = models.IntegerField(default=0)

    class Meta:
        db_table = "fact_infractions"


class FactSanctions(FactBase):
    sector = models.ForeignKey("dimensions.DimSector", on_delete=models.PROTECT)
    sanction_type = models.ForeignKey("dimensions.DimSanctionType", on_delete=models.PROTECT)
    sanctions_count = models.IntegerField(default=0)
    total_monetary_amount = models.DecimalField(
        max_digits=18, decimal_places=2, null=True, blank=True
    )

    class Meta:
        db_table = "fact_sanctions"


class FactUnlicensedEntities(FactBase):
    sector = models.ForeignKey("dimensions.DimSector", on_delete=models.PROTECT)
    unlicensed_entities_detected = models.IntegerField(default=0)
    cases_escalated_to_lea = models.IntegerField(default=0)
    ongoing_prosecution_cases = models.IntegerField(default=0)

    class Meta:
        db_table = "fact_unlicensed_entities"


class FactOutreachTraining(FactBase):
    TRAINING_TYPE_CHOICES = [
        ("in_person", "In-Person"),
        ("virtual", "Virtual"),
    ]
    sector_code = models.CharField(max_length=20, blank=True)
    training_type = models.CharField(max_length=10, choices=TRAINING_TYPE_CHOICES)
    training_sessions_conducted = models.IntegerField(default=0)
    total_participants = models.IntegerField(default=0)
    high_risk_entities_participants = models.IntegerField(default=0)
    medium_risk_entities_participants = models.IntegerField(default=0)
    low_risk_entities_participants = models.IntegerField(default=0)

    class Meta:
        db_table = "fact_outreach_training"


class FactFitProperTests(FactBase):
    REQUEST_TYPE_CHOICES = [
        ("incoming", "Incoming"),
        ("outgoing", "Outgoing"),
    ]
    request_type = models.CharField(max_length=10, choices=REQUEST_TYPE_CHOICES)
    requests_received = models.IntegerField(default=0)
    requests_responded = models.IntegerField(default=0)
    pending_requests = models.IntegerField(default=0)

    class Meta:
        db_table = "fact_fit_proper_tests"


class FactSupervisoryInfoExchange(FactBase):
    JURISDICTION_TYPE_CHOICES = [
        ("domestic", "Domestic"),
        ("foreign", "Foreign"),
    ]
    jurisdiction_type = models.CharField(max_length=10, choices=JURISDICTION_TYPE_CHOICES)
    requests_sent = models.IntegerField(default=0)
    requests_received = models.IntegerField(default=0)
    requests_responded = models.IntegerField(default=0)

    class Meta:
        db_table = "fact_supervisory_info_exchange"

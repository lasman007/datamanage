"""Submission model with FSM workflow + staging models."""
from django.conf import settings
from django.db import models
from django_fsm import FSMField, transition


class Submission(models.Model):
    FACT_TYPE_CHOICES = [
        ("ml_enforcement", "ML Enforcement"),
        ("str_statistics", "STR Statistics"),
        ("asset_recovery", "Asset Recovery"),
        ("supervisory_statistics", "Supervisory Statistics"),
    ]

    DATA_SOURCE_CHOICES = [
        ("manual", "Manual Entry"),
        ("csv_upload", "CSV Upload"),
        ("api", "API"),
    ]

    agency = models.ForeignKey(
        "dimensions.DimAgency",
        on_delete=models.PROTECT,
        related_name="submissions",
    )
    reporting_month = models.ForeignKey(
        "dimensions.DimMonth",
        on_delete=models.PROTECT,
        related_name="submissions",
    )
    fact_type = models.CharField(max_length=30, choices=FACT_TYPE_CHOICES)
    status = FSMField(default="draft", max_length=20)
    version = models.PositiveIntegerField(default=1)
    data_source = models.CharField(
        max_length=20, choices=DATA_SOURCE_CHOICES, default="manual"
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="submitted_submissions",
    )
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="reviewed_submissions",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    validation_passed = models.BooleanField(default=False)
    row_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "submission"
        ordering = ["-created_at"]
        unique_together = [("agency", "reporting_month", "fact_type", "version")]

    def __str__(self):
        return (
            f"{self.agency.abbreviation} - {self.reporting_month.code} - "
            f"{self.get_fact_type_display()} v{self.version} [{self.status}]"
        )

    @transition(field=status, source="draft", target="submitted")
    def submit(self):
        """Agency submits the data for review."""

    @transition(field=status, source="submitted", target="under_review")
    def begin_review(self):
        """National admin picks up the submission for review."""

    @transition(field=status, source=["submitted", "under_review"], target="approved")
    def approve(self):
        """National admin approves the submission."""

    @transition(field=status, source=["submitted", "under_review"], target="rejected")
    def reject(self):
        """National admin rejects the submission."""

    @transition(field=status, source="rejected", target="draft")
    def revise(self):
        """Agency creates a revision after rejection."""


class StagingBase(models.Model):
    """Abstract base for staging tables."""
    submission = models.ForeignKey(
        Submission,
        on_delete=models.CASCADE,
        related_name="%(class)s_rows",
    )
    row_number = models.PositiveIntegerField(default=0)
    validation_errors = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["row_number"]


# ── Existing staging models ───────────────────────────────────────

class StagingMLEnforcement(StagingBase):
    """Staging table for ML enforcement statistics."""
    sector_code = models.CharField(max_length=20)
    predicate_offence_code = models.CharField(max_length=20)
    ml_classification_code = models.CharField(max_length=20)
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
        db_table = "staging_ml_enforcement"
        ordering = ["row_number"]


class StagingSTRStatistics(StagingBase):
    """Staging table for STR statistics."""
    sector_code = models.CharField(max_length=20)
    risk_category_code = models.CharField(max_length=20)
    strs_received = models.IntegerField(default=0)
    strs_analyzed = models.IntegerField(default=0)
    strs_disseminated_lea = models.IntegerField(default=0)
    strs_disseminated_fiu = models.IntegerField(default=0)
    intelligence_reports_produced = models.IntegerField(default=0)
    feedback_to_reporters = models.IntegerField(default=0)
    average_analysis_days = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    class Meta:
        db_table = "staging_str_statistics"
        ordering = ["row_number"]


class StagingAssetRecovery(StagingBase):
    """Staging table for asset recovery statistics."""
    predicate_offence_code = models.CharField(max_length=20)
    asset_type_code = models.CharField(max_length=20)
    assets_frozen_count = models.IntegerField(default=0)
    assets_frozen_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    assets_seized_count = models.IntegerField(default=0)
    assets_seized_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    assets_confiscated_count = models.IntegerField(default=0)
    assets_confiscated_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    assets_returned_count = models.IntegerField(default=0)
    assets_returned_value_ngn = models.DecimalField(max_digits=18, decimal_places=2, default=0)

    class Meta:
        db_table = "staging_asset_recovery"
        ordering = ["row_number"]


# ── Supervisory Statistics staging models ────────────────────────

class StagingRegisteredEntities(StagingBase):
    """Registered entities per sector with risk breakdown."""
    sector_code = models.CharField(max_length=20)
    total_registered_entities = models.IntegerField(default=0)
    high_risk_entities = models.IntegerField(default=0)
    medium_risk_entities = models.IntegerField(default=0)
    low_risk_entities = models.IntegerField(default=0)

    class Meta:
        db_table = "staging_registered_entities"
        ordering = ["row_number"]


class StagingInspections(StagingBase):
    """Onsite and offsite inspections per sector."""
    INSPECTION_TYPE_CHOICES = [
        ("onsite", "Onsite"),
        ("offsite", "Offsite"),
    ]
    sector_code = models.CharField(max_length=20)
    inspection_type = models.CharField(max_length=10, choices=INSPECTION_TYPE_CHOICES)
    high_risk_entities_inspected = models.IntegerField(default=0)
    medium_risk_entities_inspected = models.IntegerField(default=0)
    low_risk_entities_inspected = models.IntegerField(default=0)
    total_entities_inspected = models.IntegerField(default=0)

    class Meta:
        db_table = "staging_inspections"
        ordering = ["row_number"]


class StagingInfractions(StagingBase):
    """AML/CFT infractions detected per sector and category."""
    sector_code = models.CharField(max_length=20)
    infraction_category_code = models.CharField(max_length=20)
    infractions_count = models.IntegerField(default=0)

    class Meta:
        db_table = "staging_infractions"
        ordering = ["row_number"]


class StagingSanctions(StagingBase):
    """Sanctions issued per sector and sanction type."""
    sector_code = models.CharField(max_length=20)
    sanction_type_code = models.CharField(max_length=20)
    sanctions_count = models.IntegerField(default=0)
    total_monetary_amount = models.DecimalField(
        max_digits=18, decimal_places=2, null=True, blank=True
    )

    class Meta:
        db_table = "staging_sanctions"
        ordering = ["row_number"]


class StagingUnlicensedEntities(StagingBase):
    """Unlicensed entities detected per sector."""
    sector_code = models.CharField(max_length=20)
    unlicensed_entities_detected = models.IntegerField(default=0)
    cases_escalated_to_lea = models.IntegerField(default=0)
    ongoing_prosecution_cases = models.IntegerField(default=0)

    class Meta:
        db_table = "staging_unlicensed_entities"
        ordering = ["row_number"]


class StagingOutreachTraining(StagingBase):
    """Outreach and training activities."""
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
        db_table = "staging_outreach_training"
        ordering = ["row_number"]


class StagingFitProperTests(StagingBase):
    """Fit and proper test requests."""
    REQUEST_TYPE_CHOICES = [
        ("incoming", "Incoming"),
        ("outgoing", "Outgoing"),
    ]
    request_type = models.CharField(max_length=10, choices=REQUEST_TYPE_CHOICES)
    requests_received = models.IntegerField(default=0)
    requests_responded = models.IntegerField(default=0)
    pending_requests = models.IntegerField(default=0)

    class Meta:
        db_table = "staging_fit_proper_tests"
        ordering = ["row_number"]


class StagingSupervisoryInfoExchange(StagingBase):
    """Supervisory information exchange (domestic and foreign)."""
    JURISDICTION_TYPE_CHOICES = [
        ("domestic", "Domestic"),
        ("foreign", "Foreign"),
    ]
    jurisdiction_type = models.CharField(max_length=10, choices=JURISDICTION_TYPE_CHOICES)
    requests_sent = models.IntegerField(default=0)
    requests_received = models.IntegerField(default=0)
    requests_responded = models.IntegerField(default=0)

    class Meta:
        db_table = "staging_supervisory_info_exchange"
        ordering = ["row_number"]

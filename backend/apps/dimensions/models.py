"""Dimension models for the AML/CFT Statistical Data Portal."""
from django.db import models


class DimBase(models.Model):
    """Abstract base model for all dimension tables."""

    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        abstract = True
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimMonth(DimBase):
    """Reporting period dimension (monthly granularity)."""

    year = models.IntegerField()
    month = models.IntegerField()
    quarter = models.IntegerField()
    is_locked = models.BooleanField(default=False)
    submission_deadline = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "dim_month"
        ordering = ["sort_order", "name"]
        unique_together = [("year", "month")]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimAgency(DimBase):
    """Government agencies and regulatory bodies involved in AML/CFT."""

    AGENCY_TYPE_CHOICES = [
        ("LEA", "Law Enforcement Agency"),
        ("FIU", "Financial Intelligence Unit"),
        ("REGULATOR", "Regulator"),
        ("CUSTOMS", "Customs"),
        ("MOJ", "Ministry of Justice"),
        ("OTHER", "Other"),
    ]

    abbreviation = models.CharField(max_length=20)
    agency_type = models.CharField(max_length=20, choices=AGENCY_TYPE_CHOICES)
    parent_ministry = models.CharField(max_length=200, blank=True)
    contact_email = models.EmailField(blank=True)

    class Meta:
        db_table = "dim_agency"
        ordering = ["sort_order", "name"]
        verbose_name_plural = "agencies"

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimSector(DimBase):
    """Reporting entity sectors (Banking, Insurance, DNFBPs, etc.)."""

    description = models.TextField(blank=True)

    class Meta:
        db_table = "dim_sector"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimPredicateOffence(DimBase):
    """Predicate offences for money laundering as defined by FATF."""

    fatf_category = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "dim_predicate_offence"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimMLClassification(DimBase):
    """Money laundering classification stages (Placement, Layering, Integration)."""

    description = models.TextField(blank=True)

    class Meta:
        db_table = "dim_ml_classification"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimSanctionType(DimBase):
    """Types of sanctions and enforcement actions."""

    description = models.TextField(blank=True)

    class Meta:
        db_table = "dim_sanction_type"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimAssetType(DimBase):
    """Types of assets subject to seizure, freezing, or confiscation."""

    description = models.TextField(blank=True)

    class Meta:
        db_table = "dim_asset_type"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimRiskCategory(DimBase):
    """Risk categories for AML/CFT risk assessment."""

    RISK_LEVEL_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("VERY_HIGH", "Very High"),
    ]

    risk_level = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "dim_risk_category"
        ordering = ["sort_order", "name"]
        verbose_name_plural = "risk categories"

    def __str__(self):
        return f"{self.code} - {self.name}"


class DimInfractionCategory(DimBase):
    """Categories of AML/CFT infractions identified during supervision."""

    description = models.TextField(blank=True)

    class Meta:
        db_table = "dim_infraction_category"
        ordering = ["sort_order", "name"]
        verbose_name_plural = "infraction categories"

    def __str__(self):
        return f"{self.code} - {self.name}"

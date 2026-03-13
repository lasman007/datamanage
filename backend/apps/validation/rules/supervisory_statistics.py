"""Validation rules for Supervisory Statistics submissions."""
from apps.dimensions.models import DimSector, DimInfractionCategory, DimSanctionType
from apps.submissions.models import (
    StagingRegisteredEntities, StagingInspections, StagingInfractions,
    StagingSanctions, StagingUnlicensedEntities, StagingOutreachTraining,
    StagingFitProperTests, StagingSupervisoryInfoExchange,
)
from apps.validation.engine import BaseFactValidator, ValidatorRegistry, ValidationError


@ValidatorRegistry.register
class SupervisoryStatisticsValidator(BaseFactValidator):
    fact_type = "supervisory_statistics"

    def get_staging_model(self):
        # Primary model for row iteration — registered entities
        return StagingRegisteredEntities

    def validate_row(self, row):
        """Validate a single registered entities row."""
        errors = []
        n = row.row_number

        # Reference code check
        err = self._check_ref_code(row, "sector_code", DimSector, n)
        if err:
            errors.append(err)

        # Non-negative checks
        for field in [
            "total_registered_entities",
            "high_risk_entities",
            "medium_risk_entities",
            "low_risk_entities",
        ]:
            err = self._check_non_negative(row, field, n)
            if err:
                errors.append(err)

        # Rule 1: high + medium + low must equal total
        total = row.total_registered_entities
        breakdown = row.high_risk_entities + row.medium_risk_entities + row.low_risk_entities
        if total > 0 and breakdown != total:
            errors.append(ValidationError(
                row=n,
                field="total_registered_entities",
                code="RISK_BREAKDOWN_MISMATCH",
                message=(
                    f"Row {n}: high ({row.high_risk_entities}) + medium "
                    f"({row.medium_risk_entities}) + low ({row.low_risk_entities}) "
                    f"= {breakdown}, expected {total}"
                ),
            ))

        return errors

    def validate_submission(self, submission, rows):
        """Cross-table submission-level validation."""
        errors = []

        # Build registered entity totals per sector for cross-table checks
        registered_by_sector = {}
        for row in rows:
            registered_by_sector[row.sector_code] = row.total_registered_entities

        # ── Validate inspections ──────────────────────────────────
        for row in StagingInspections.objects.filter(submission=submission):
            n = row.row_number

            err = self._check_ref_code(row, "sector_code", DimSector, n)
            if err:
                errors.append(err)

            for field in [
                "high_risk_entities_inspected",
                "medium_risk_entities_inspected",
                "low_risk_entities_inspected",
                "total_entities_inspected",
            ]:
                err = self._check_non_negative(row, field, n)
                if err:
                    errors.append(err)

            # Rule 2: inspected counts cannot exceed registered entities
            total_registered = registered_by_sector.get(row.sector_code, 0)
            if total_registered > 0 and row.total_entities_inspected > total_registered:
                errors.append(ValidationError(
                    row=n,
                    field="total_entities_inspected",
                    code="INSPECTED_EXCEEDS_REGISTERED",
                    message=(
                        f"Inspections row {n}: total_entities_inspected "
                        f"({row.total_entities_inspected}) exceeds registered "
                        f"entities ({total_registered}) for sector '{row.sector_code}'"
                    ),
                ))

            # Inspection type check
            if row.inspection_type not in ("onsite", "offsite"):
                errors.append(ValidationError(
                    row=n,
                    field="inspection_type",
                    code="INVALID_INSPECTION_TYPE",
                    message=f"Inspections row {n}: invalid inspection_type '{row.inspection_type}'",
                ))

        # ── Validate infractions ──────────────────────────────────
        infraction_counts_by_sector = {}
        for row in StagingInfractions.objects.filter(submission=submission):
            n = row.row_number

            err = self._check_ref_code(row, "sector_code", DimSector, n)
            if err:
                errors.append(err)

            err = self._check_ref_code(row, "infraction_category_code", DimInfractionCategory, n)
            if err:
                errors.append(err)

            err = self._check_non_negative(row, "infractions_count", n)
            if err:
                errors.append(err)

            # Accumulate infraction counts per sector for Rule 3
            infraction_counts_by_sector[row.sector_code] = (
                infraction_counts_by_sector.get(row.sector_code, 0) + row.infractions_count
            )

        # ── Validate sanctions ────────────────────────────────────
        for row in StagingSanctions.objects.filter(submission=submission):
            n = row.row_number

            err = self._check_ref_code(row, "sector_code", DimSector, n)
            if err:
                errors.append(err)

            err = self._check_ref_code(row, "sanction_type_code", DimSanctionType, n)
            if err:
                errors.append(err)

            err = self._check_non_negative(row, "sanctions_count", n)
            if err:
                errors.append(err)

            # Monetary amount must be non-negative if provided
            if row.total_monetary_amount is not None and row.total_monetary_amount < 0:
                errors.append(ValidationError(
                    row=n,
                    field="total_monetary_amount",
                    code="NEGATIVE_VALUE",
                    message=f"Sanctions row {n}: total_monetary_amount cannot be negative",
                ))

            # Rule 3: sanctions_count <= infractions_count for the same sector (warning only)
            infraction_total = infraction_counts_by_sector.get(row.sector_code, 0)
            if infraction_total > 0 and row.sanctions_count > infraction_total:
                errors.append(ValidationError(
                    row=n,
                    field="sanctions_count",
                    code="SANCTIONS_EXCEED_INFRACTIONS",
                    message=(
                        f"Sanctions row {n}: sanctions_count ({row.sanctions_count}) "
                        f"exceeds total infractions ({infraction_total}) "
                        f"for sector '{row.sector_code}'"
                    ),
                    severity="warning",
                ))

        # ── Validate unlicensed entities ──────────────────────────
        for row in StagingUnlicensedEntities.objects.filter(submission=submission):
            n = row.row_number

            err = self._check_ref_code(row, "sector_code", DimSector, n)
            if err:
                errors.append(err)

            for field in [
                "unlicensed_entities_detected",
                "cases_escalated_to_lea",
                "ongoing_prosecution_cases",
            ]:
                err = self._check_non_negative(row, field, n)
                if err:
                    errors.append(err)

        # ── Validate outreach & training ──────────────────────────
        for row in StagingOutreachTraining.objects.filter(submission=submission):
            n = row.row_number

            for field in [
                "training_sessions_conducted",
                "total_participants",
                "high_risk_entities_participants",
                "medium_risk_entities_participants",
                "low_risk_entities_participants",
            ]:
                err = self._check_non_negative(row, field, n)
                if err:
                    errors.append(err)

            if row.training_type not in ("in_person", "virtual"):
                errors.append(ValidationError(
                    row=n,
                    field="training_type",
                    code="INVALID_TRAINING_TYPE",
                    message=f"Outreach row {n}: invalid training_type '{row.training_type}'",
                ))

        # ── Validate fit & proper tests ───────────────────────────
        for row in StagingFitProperTests.objects.filter(submission=submission):
            n = row.row_number

            for field in ["requests_received", "requests_responded", "pending_requests"]:
                err = self._check_non_negative(row, field, n)
                if err:
                    errors.append(err)

            if row.request_type not in ("incoming", "outgoing"):
                errors.append(ValidationError(
                    row=n,
                    field="request_type",
                    code="INVALID_REQUEST_TYPE",
                    message=f"Fit & Proper row {n}: invalid request_type '{row.request_type}'",
                ))

        # ── Validate info exchange ────────────────────────────────
        for row in StagingSupervisoryInfoExchange.objects.filter(submission=submission):
            n = row.row_number

            for field in ["requests_sent", "requests_received", "requests_responded"]:
                err = self._check_non_negative(row, field, n)
                if err:
                    errors.append(err)

            if row.jurisdiction_type not in ("domestic", "foreign"):
                errors.append(ValidationError(
                    row=n,
                    field="jurisdiction_type",
                    code="INVALID_JURISDICTION_TYPE",
                    message=f"Info Exchange row {n}: invalid jurisdiction_type '{row.jurisdiction_type}'",
                ))

        return errors

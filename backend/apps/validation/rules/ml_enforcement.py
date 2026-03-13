"""Validator for ML Enforcement staging data."""
from apps.dimensions.models import DimSector, DimPredicateOffence, DimMLClassification
from apps.submissions.models import StagingMLEnforcement
from apps.validation.engine import BaseFactValidator, ValidationError, ValidatorRegistry


@ValidatorRegistry.register
class MLEnforcementValidator(BaseFactValidator):
    fact_type = "ml_enforcement"

    def get_staging_model(self):
        return StagingMLEnforcement

    def validate_row(self, row):
        errors = []
        rn = row.row_number

        # Referential integrity
        for field, model in [
            ("sector_code", DimSector),
            ("predicate_offence_code", DimPredicateOffence),
            ("ml_classification_code", DimMLClassification),
        ]:
            err = self._check_ref_code(row, field, model, rn)
            if err:
                errors.append(err)

        # Non-negative checks
        numeric_fields = [
            "investigations_opened", "investigations_closed",
            "prosecutions_initiated", "prosecutions_completed",
            "convictions", "acquittals", "cases_pending",
            "sanctions_applied", "total_fines_ngn",
        ]
        for field in numeric_fields:
            err = self._check_non_negative(row, field, rn)
            if err:
                errors.append(err)

        # Logical: convictions + acquittals <= prosecutions_completed
        if (row.convictions + row.acquittals) > row.prosecutions_completed:
            errors.append(ValidationError(
                row=rn,
                field="convictions",
                code="LOGICAL_MISMATCH",
                message=(
                    f"Convictions ({row.convictions}) + Acquittals ({row.acquittals}) "
                    f"cannot exceed Prosecutions Completed ({row.prosecutions_completed})"
                ),
            ))

        # Logical: prosecutions_completed <= prosecutions_initiated
        if row.prosecutions_completed > row.prosecutions_initiated:
            errors.append(ValidationError(
                row=rn,
                field="prosecutions_completed",
                code="LOGICAL_MISMATCH",
                message=(
                    f"Prosecutions Completed ({row.prosecutions_completed}) "
                    f"cannot exceed Prosecutions Initiated ({row.prosecutions_initiated})"
                ),
                severity="warning",
            ))

        return errors

    def validate_submission(self, submission, rows):
        errors = []
        if not rows.exists():
            errors.append(ValidationError(
                row=None, field="", code="NO_DATA",
                message="Submission has no data rows",
            ))
        return errors

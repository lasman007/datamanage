"""Validator for STR Statistics staging data."""
from apps.dimensions.models import DimSector, DimRiskCategory
from apps.submissions.models import StagingSTRStatistics
from apps.validation.engine import BaseFactValidator, ValidationError, ValidatorRegistry


@ValidatorRegistry.register
class STRStatisticsValidator(BaseFactValidator):
    fact_type = "str_statistics"

    def get_staging_model(self):
        return StagingSTRStatistics

    def validate_row(self, row):
        errors = []
        rn = row.row_number

        # Referential integrity
        for field, model in [
            ("sector_code", DimSector),
            ("risk_category_code", DimRiskCategory),
        ]:
            err = self._check_ref_code(row, field, model, rn)
            if err:
                errors.append(err)

        # Non-negative checks
        numeric_fields = [
            "strs_received", "strs_analyzed",
            "strs_disseminated_lea", "strs_disseminated_fiu",
            "intelligence_reports_produced", "feedback_to_reporters",
            "average_analysis_days",
        ]
        for field in numeric_fields:
            err = self._check_non_negative(row, field, rn)
            if err:
                errors.append(err)

        # Logical: analyzed <= received
        if row.strs_analyzed > row.strs_received:
            errors.append(ValidationError(
                row=rn,
                field="strs_analyzed",
                code="LOGICAL_MISMATCH",
                message=(
                    f"STRs Analyzed ({row.strs_analyzed}) "
                    f"cannot exceed STRs Received ({row.strs_received})"
                ),
            ))

        # Logical: disseminated <= analyzed
        total_disseminated = row.strs_disseminated_lea + row.strs_disseminated_fiu
        if total_disseminated > row.strs_analyzed:
            errors.append(ValidationError(
                row=rn,
                field="strs_disseminated_lea",
                code="LOGICAL_MISMATCH",
                message=(
                    f"Total disseminated ({total_disseminated}) "
                    f"cannot exceed STRs Analyzed ({row.strs_analyzed})"
                ),
                severity="warning",
            ))

        # Reasonable range: average_analysis_days
        if row.average_analysis_days > 365:
            errors.append(ValidationError(
                row=rn,
                field="average_analysis_days",
                code="OUTLIER",
                message=f"Average analysis days ({row.average_analysis_days}) exceeds 365",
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

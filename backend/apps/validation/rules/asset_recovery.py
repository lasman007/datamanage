"""Validator for Asset Recovery staging data."""
from apps.dimensions.models import DimPredicateOffence, DimAssetType
from apps.submissions.models import StagingAssetRecovery
from apps.validation.engine import BaseFactValidator, ValidationError, ValidatorRegistry


@ValidatorRegistry.register
class AssetRecoveryValidator(BaseFactValidator):
    fact_type = "asset_recovery"

    def get_staging_model(self):
        return StagingAssetRecovery

    def validate_row(self, row):
        errors = []
        rn = row.row_number

        # Referential integrity
        for field, model in [
            ("predicate_offence_code", DimPredicateOffence),
            ("asset_type_code", DimAssetType),
        ]:
            err = self._check_ref_code(row, field, model, rn)
            if err:
                errors.append(err)

        # Non-negative checks on all count and value fields
        numeric_fields = [
            "assets_frozen_count", "assets_frozen_value_ngn",
            "assets_seized_count", "assets_seized_value_ngn",
            "assets_confiscated_count", "assets_confiscated_value_ngn",
            "assets_returned_count", "assets_returned_value_ngn",
        ]
        for field in numeric_fields:
            err = self._check_non_negative(row, field, rn)
            if err:
                errors.append(err)

        # Logical: confiscated <= seized (you confiscate from seized assets)
        if row.assets_confiscated_count > row.assets_seized_count:
            errors.append(ValidationError(
                row=rn,
                field="assets_confiscated_count",
                code="LOGICAL_MISMATCH",
                message=(
                    f"Confiscated count ({row.assets_confiscated_count}) "
                    f"cannot exceed Seized count ({row.assets_seized_count})"
                ),
                severity="warning",
            ))

        # Logical: returned <= confiscated
        if row.assets_returned_count > row.assets_confiscated_count:
            errors.append(ValidationError(
                row=rn,
                field="assets_returned_count",
                code="LOGICAL_MISMATCH",
                message=(
                    f"Returned count ({row.assets_returned_count}) "
                    f"cannot exceed Confiscated count ({row.assets_confiscated_count})"
                ),
                severity="warning",
            ))

        # Value consistency: if count > 0 but value = 0, warn
        pairs = [
            ("assets_frozen_count", "assets_frozen_value_ngn"),
            ("assets_seized_count", "assets_seized_value_ngn"),
            ("assets_confiscated_count", "assets_confiscated_value_ngn"),
            ("assets_returned_count", "assets_returned_value_ngn"),
        ]
        for count_field, value_field in pairs:
            count_val = getattr(row, count_field, 0)
            value_val = getattr(row, value_field, 0)
            if count_val > 0 and value_val == 0:
                errors.append(ValidationError(
                    row=rn,
                    field=value_field,
                    code="ZERO_VALUE_WITH_COUNT",
                    message=f"{value_field} is 0 but {count_field} is {count_val}",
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

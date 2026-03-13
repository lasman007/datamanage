"""Validation engine: BaseFactValidator ABC + ValidatorRegistry."""
from abc import ABC, abstractmethod


class ValidationError:
    """Structured validation error."""

    def __init__(self, row, field, code, message, severity="error"):
        self.row = row
        self.field = field
        self.code = code
        self.message = message
        self.severity = severity  # 'error' or 'warning'

    def to_dict(self):
        return {
            "row": self.row,
            "field": self.field,
            "code": self.code,
            "message": self.message,
            "severity": self.severity,
        }


class BaseFactValidator(ABC):
    """
    Abstract base for fact table validators.
    Subclasses implement validate_row() and optionally validate_submission().
    """

    fact_type: str = ""

    def __init__(self):
        self._valid_codes_cache = {}

    def validate(self, submission):
        """
        Validate all staging rows for a submission.
        Returns (is_valid, errors_by_row).
        """
        errors = []
        staging_model = self.get_staging_model()
        rows = staging_model.objects.filter(submission=submission).order_by("row_number")

        for row in rows:
            row_errors = self.validate_row(row)
            if row_errors:
                row.validation_errors = [e.to_dict() for e in row_errors]
                row.save(update_fields=["validation_errors"])
                errors.extend(row_errors)
            else:
                if row.validation_errors:
                    row.validation_errors = []
                    row.save(update_fields=["validation_errors"])

        # Cross-row / submission-level validation
        submission_errors = self.validate_submission(submission, rows)
        errors.extend(submission_errors)

        is_valid = not any(e.severity == "error" for e in errors)
        return is_valid, [e.to_dict() for e in errors]

    @abstractmethod
    def validate_row(self, row):
        """Validate a single staging row. Return list of ValidationError."""

    def validate_submission(self, submission, rows):
        """Optional cross-row validation. Return list of ValidationError."""
        return []

    @abstractmethod
    def get_staging_model(self):
        """Return the staging model class."""

    def _get_valid_codes(self, model):
        """Cache and return set of active codes for a dimension model."""
        key = model.__name__
        if key not in self._valid_codes_cache:
            self._valid_codes_cache[key] = set(
                model.objects.filter(is_active=True).values_list("code", flat=True)
            )
        return self._valid_codes_cache[key]

    def _check_non_negative(self, row, field_name, row_num):
        """Check that a numeric field is non-negative."""
        value = getattr(row, field_name, 0)
        if value is not None and value < 0:
            return ValidationError(
                row=row_num,
                field=field_name,
                code="NEGATIVE_VALUE",
                message=f"{field_name} cannot be negative (got {value})",
            )
        return None

    def _check_ref_code(self, row, field_name, model, row_num):
        """Check that a code references a valid dimension entry."""
        code = getattr(row, field_name, "")
        if not code:
            return ValidationError(
                row=row_num,
                field=field_name,
                code="MISSING_CODE",
                message=f"{field_name} is required",
            )
        valid = self._get_valid_codes(model)
        if code not in valid:
            return ValidationError(
                row=row_num,
                field=field_name,
                code="INVALID_CODE",
                message=f"'{code}' is not a valid {model.__name__} code",
            )
        return None


class ValidatorRegistry:
    """Registry mapping fact_type to validator instances."""

    _validators = {}

    @classmethod
    def register(cls, validator_class):
        """Register a validator class."""
        cls._validators[validator_class.fact_type] = validator_class
        return validator_class

    @classmethod
    def get(cls, fact_type):
        """Get a validator instance for a fact type."""
        validator_class = cls._validators.get(fact_type)
        if not validator_class:
            raise ValueError(f"No validator registered for fact_type '{fact_type}'")
        return validator_class()

    @classmethod
    def has(cls, fact_type):
        return fact_type in cls._validators

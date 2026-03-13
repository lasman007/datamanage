"""SubmissionService: orchestrator tying validation + FSM transitions + ETL."""
from django.utils import timezone
from apps.validation.engine import ValidatorRegistry
import apps.validation.rules  # noqa: F401 - trigger registration
from apps.warehouse.etl import ETLRegistry


class SubmissionService:
    """High-level service for submission workflow operations."""

    @staticmethod
    def validate(submission):
        """Run validation for a submission, update its state."""
        from .models import Submission
        validator = ValidatorRegistry.get(submission.fact_type)
        is_valid, errors = validator.validate(submission)

        staging_model = validator.get_staging_model()
        submission.validation_passed = is_valid
        submission.row_count = staging_model.objects.filter(
            submission=submission
        ).count()
        submission.save(update_fields=["validation_passed", "row_count"])
        return is_valid, errors

    @staticmethod
    def submit(submission, user):
        """Validate and submit a submission."""
        is_valid, errors = SubmissionService.validate(submission)
        if not is_valid:
            return False, errors

        submission.submit()  # FSM transition
        submission.submitted_by = user
        submission.submitted_at = timezone.now()
        submission.save()
        return True, []

    @staticmethod
    def approve(submission, user, review_notes=""):
        """Approve a submission and trigger ETL."""
        submission.approve()  # FSM transition
        submission.reviewed_by = user
        submission.reviewed_at = timezone.now()
        submission.review_notes = review_notes
        submission.save()

        # Load into warehouse
        rows_loaded = ETLRegistry.load(submission)
        return rows_loaded

    @staticmethod
    def reject(submission, user, review_notes):
        """Reject a submission."""
        submission.reject()  # FSM transition
        submission.reviewed_by = user
        submission.reviewed_at = timezone.now()
        submission.review_notes = review_notes
        submission.save()

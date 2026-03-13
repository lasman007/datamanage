"""Django signals for auto-logging submission status changes."""
from django.db.models.signals import pre_save
from django.dispatch import receiver
from apps.submissions.models import Submission
from .services import AuditLogger


@receiver(pre_save, sender=Submission)
def log_submission_status_change(sender, instance, **kwargs):
    """Log when a submission's status changes."""
    if not instance.pk:
        return  # New object, will be logged by view

    try:
        old = Submission.objects.get(pk=instance.pk)
    except Submission.DoesNotExist:
        return

    if old.status != instance.status:
        action_map = {
            "submitted": "SUBMIT",
            "approved": "APPROVE",
            "rejected": "REJECT",
        }
        action = action_map.get(instance.status, "UPDATE")
        user = instance.reviewed_by or instance.submitted_by
        AuditLogger.log(
            user=user,
            action=action,
            resource_type="Submission",
            resource_id=instance.pk,
            details={
                "old_status": old.status,
                "new_status": instance.status,
                "fact_type": instance.fact_type,
                "agency": instance.agency.abbreviation if instance.agency else "",
                "month": instance.reporting_month.code if instance.reporting_month else "",
                "review_notes": instance.review_notes or "",
            },
        )

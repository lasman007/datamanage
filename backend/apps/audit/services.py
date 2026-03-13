"""AuditLogger utility for creating audit log entries."""
from .models import AuditLog


class AuditLogger:
    @staticmethod
    def log(user=None, action="", resource_type="", resource_id="",
            details=None, ip_address=None, agency=None):
        """Create an immutable audit log entry."""
        if user and not agency:
            agency = getattr(user, "agency", None)
        AuditLog.objects.create(
            user=user,
            agency=agency,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id),
            details=details or {},
            ip_address=ip_address,
        )

    @staticmethod
    def get_client_ip(request):
        """Extract client IP from request."""
        x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded:
            return x_forwarded.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")

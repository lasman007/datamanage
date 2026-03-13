"""Core mixins for agency-scoped data access."""


class AgencyScopedQuerySetMixin:
    """
    Mixin for ViewSets that automatically filters querysets by the
    requesting user's agency. National admins see all data.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role == "national_admin":
            return qs
        if hasattr(qs.model, "agency"):
            return qs.filter(agency=user.agency)
        if hasattr(qs.model, "submission"):
            return qs.filter(submission__agency=user.agency)
        return qs

from rest_framework.permissions import BasePermission


class IsNationalAdmin(BasePermission):
    """Allow access only to users with the national_admin role."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "national_admin"
        )


class IsAgencyAdmin(BasePermission):
    """Allow access to agency_admin or national_admin roles."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("agency_admin", "national_admin")
        )


class IsOwnerAgency(BasePermission):
    """
    Object-level permission: the requesting user's agency must
    match the object's agency.
    """

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        # National admins may access any agency's objects
        if request.user.role == "national_admin":
            return True
        return (
            hasattr(obj, "agency")
            and obj.agency_id == request.user.agency_id
        )


class CanSubmitData(BasePermission):
    """Allow access to users whose can_submit property is True."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.can_submit
        )


class CanApproveData(BasePermission):
    """Allow access to users whose can_approve property is True."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.can_approve
        )

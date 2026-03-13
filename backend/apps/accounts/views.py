from rest_framework import status
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import User
from .permissions import IsNationalAdmin
from .serializers import (
    CustomTokenObtainPairSerializer,
    UserCreateSerializer,
    UserSerializer,
)


# ── JWT ─────────────────────────────────────────────────────────


class CustomTokenObtainPairView(TokenObtainPairView):
    """Login endpoint that returns a JWT with custom claims."""

    serializer_class = CustomTokenObtainPairSerializer


# ── Profile (/me) ──────────────────────────────────────────────


class UserProfileView(RetrieveUpdateAPIView):
    """
    Retrieve or update the authenticated user's own profile.
    """

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# ── User management (admin) ────────────────────────────────────


class UserViewSet(ModelViewSet):
    """
    Admin-only user CRUD.

    * **national_admin** -- full CRUD on all users.
    * **agency_admin** -- list / retrieve users within own agency.
    """

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    def get_queryset(self):
        user = self.request.user
        qs = User.objects.select_related("agency").order_by("id")
        if user.role == "national_admin":
            return qs
        # agency_admin sees only their own agency's users
        return qs.filter(agency=user.agency)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        # create, update, partial_update, destroy
        return [IsNationalAdmin()]

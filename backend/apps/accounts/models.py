from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model for the AML/CFT Statistical Data Portal.
    Extends Django's AbstractUser with role-based access control
    and agency affiliation.
    """

    ROLE_CHOICES = [
        ("national_admin", "National Admin"),
        ("agency_admin", "Agency Admin"),
        ("agency_analyst", "Agency Analyst"),
        ("viewer", "Viewer"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="agency_analyst",
    )
    agency = models.ForeignKey(
        "dimensions.DimAgency",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="users",
        help_text="Nullable for national_admin users who oversee all agencies.",
    )
    phone = models.CharField(max_length=30, blank=True)
    designation = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = "auth_user"

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    # ── Role helper properties ──────────────────────────────────

    @property
    def is_national_admin(self):
        return self.role == "national_admin"

    @property
    def is_agency_admin(self):
        return self.role == "agency_admin"

    @property
    def can_submit(self):
        """Agency analysts and any admin role may submit data."""
        return self.role in ("agency_analyst", "agency_admin", "national_admin")

    @property
    def can_approve(self):
        """Only national admins may approve submissions."""
        return self.role == "national_admin"

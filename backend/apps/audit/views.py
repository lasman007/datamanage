"""Admin-only audit trail viewer."""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework import serializers
from apps.accounts.permissions import IsNationalAdmin
from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    agency = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = [
            "id", "timestamp", "user", "agency", "action",
            "resource_type", "resource_id", "details", "ip_address",
        ]

    def get_user(self, obj):
        return obj.user.username if obj.user else ""

    def get_agency(self, obj):
        return obj.agency.abbreviation if obj.agency else ""


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("user", "agency")
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsNationalAdmin]
    filterset_fields = ["action", "resource_type", "user"]
    ordering_fields = ["timestamp"]
    search_fields = ["resource_type", "resource_id", "user__username"]

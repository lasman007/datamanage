"""Read-only fact table views."""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from apps.core.mixins import AgencyScopedQuerySetMixin
from .models import FactMLEnforcement, FactSTRStatistics, FactAssetRecovery
from .serializers import (
    FactMLEnforcementSerializer, FactSTRStatisticsSerializer,
    FactAssetRecoverySerializer,
)


class FactMLEnforcementViewSet(AgencyScopedQuerySetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = FactMLEnforcement.objects.select_related(
        "agency", "reporting_month", "sector", "predicate_offence", "ml_classification",
    )
    serializer_class = FactMLEnforcementSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["agency", "reporting_month", "sector", "predicate_offence"]


class FactSTRStatisticsViewSet(AgencyScopedQuerySetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = FactSTRStatistics.objects.select_related(
        "agency", "reporting_month", "sector", "risk_category",
    )
    serializer_class = FactSTRStatisticsSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["agency", "reporting_month", "sector", "risk_category"]


class FactAssetRecoveryViewSet(AgencyScopedQuerySetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = FactAssetRecovery.objects.select_related(
        "agency", "reporting_month", "predicate_offence", "asset_type",
    )
    serializer_class = FactAssetRecoverySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["agency", "reporting_month", "predicate_offence", "asset_type"]

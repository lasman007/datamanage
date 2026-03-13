from rest_framework import filters, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.accounts.permissions import IsNationalAdmin
from apps.dimensions.models import (
    DimAgency,
    DimAssetType,
    DimMLClassification,
    DimMonth,
    DimPredicateOffence,
    DimRiskCategory,
    DimSanctionType,
    DimSector,
)
from apps.dimensions.serializers import (
    DimAgencySerializer,
    DimAssetTypeSerializer,
    DimMLClassificationSerializer,
    DimMonthSerializer,
    DimPredicateOffenceSerializer,
    DimRiskCategorySerializer,
    DimSanctionTypeSerializer,
    DimSectorSerializer,
)


class DimBaseViewSet(viewsets.ModelViewSet):
    """Base ViewSet for all dimension models.

    - list/retrieve: any authenticated user
    - create/update/delete: National Admin only
    - Filters by is_active and supports search by code/name.
    """

    filter_backends = [filters.SearchFilter]
    search_fields = ["code", "name"]

    def get_queryset(self):
        queryset = super().get_queryset()
        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == "true")
        return queryset

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]
        return [IsNationalAdmin()]


class DimMonthViewSet(DimBaseViewSet):
    queryset = DimMonth.objects.all()
    serializer_class = DimMonthSerializer


class DimAgencyViewSet(DimBaseViewSet):
    queryset = DimAgency.objects.all()
    serializer_class = DimAgencySerializer


class DimSectorViewSet(DimBaseViewSet):
    queryset = DimSector.objects.all()
    serializer_class = DimSectorSerializer


class DimPredicateOffenceViewSet(DimBaseViewSet):
    queryset = DimPredicateOffence.objects.all()
    serializer_class = DimPredicateOffenceSerializer


class DimMLClassificationViewSet(DimBaseViewSet):
    queryset = DimMLClassification.objects.all()
    serializer_class = DimMLClassificationSerializer


class DimSanctionTypeViewSet(DimBaseViewSet):
    queryset = DimSanctionType.objects.all()
    serializer_class = DimSanctionTypeSerializer


class DimAssetTypeViewSet(DimBaseViewSet):
    queryset = DimAssetType.objects.all()
    serializer_class = DimAssetTypeSerializer


class DimRiskCategoryViewSet(DimBaseViewSet):
    queryset = DimRiskCategory.objects.all()
    serializer_class = DimRiskCategorySerializer

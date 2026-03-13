from rest_framework.routers import DefaultRouter

from apps.dimensions.views import (
    DimAgencyViewSet,
    DimAssetTypeViewSet,
    DimMLClassificationViewSet,
    DimMonthViewSet,
    DimPredicateOffenceViewSet,
    DimRiskCategoryViewSet,
    DimSanctionTypeViewSet,
    DimSectorViewSet,
)

router = DefaultRouter()
router.register(r"months", DimMonthViewSet, basename="dimmonth")
router.register(r"agencies", DimAgencyViewSet, basename="dimagency")
router.register(r"sectors", DimSectorViewSet, basename="dimsector")
router.register(r"predicate-offences", DimPredicateOffenceViewSet, basename="dimpredicateoffence")
router.register(r"ml-classifications", DimMLClassificationViewSet, basename="dimmlclassification")
router.register(r"sanction-types", DimSanctionTypeViewSet, basename="dimsanctiontype")
router.register(r"asset-types", DimAssetTypeViewSet, basename="dimassettype")
router.register(r"risk-categories", DimRiskCategoryViewSet, basename="dimriskcategory")

urlpatterns = router.urls

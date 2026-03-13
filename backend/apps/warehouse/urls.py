from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FactMLEnforcementViewSet, FactSTRStatisticsViewSet, FactAssetRecoveryViewSet,
)

router = DefaultRouter()
router.register("ml-enforcement", FactMLEnforcementViewSet, basename="fact-ml-enforcement")
router.register("str-statistics", FactSTRStatisticsViewSet, basename="fact-str-statistics")
router.register("asset-recovery", FactAssetRecoveryViewSet, basename="fact-asset-recovery")

urlpatterns = [
    path("", include(router.urls)),
]

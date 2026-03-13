from django.urls import path
from .views import (
    DashboardSummaryView, MonthlyTrendsView,
    AgencyComplianceView, NationalSummaryView,
)

urlpatterns = [
    path("dashboard/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("trends/", MonthlyTrendsView.as_view(), name="monthly-trends"),
    path("compliance/", AgencyComplianceView.as_view(), name="agency-compliance"),
    path("national-summary/", NationalSummaryView.as_view(), name="national-summary"),
]

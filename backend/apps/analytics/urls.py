from django.urls import path
from .views import (
    DashboardSummaryView, MonthlyTrendsView,
    AgencyComplianceView, NationalSummaryView,
    ReportDataView, ReportExportView,
)

urlpatterns = [
    path("dashboard/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("trends/", MonthlyTrendsView.as_view(), name="monthly-trends"),
    path("compliance/", AgencyComplianceView.as_view(), name="agency-compliance"),
    path("national-summary/", NationalSummaryView.as_view(), name="national-summary"),
    path("reports/", ReportDataView.as_view(), name="report-data"),
    path("reports/export/", ReportExportView.as_view(), name="report-export"),
]

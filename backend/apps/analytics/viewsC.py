"""Analytics API endpoints."""
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.permissions import IsNationalAdmin
from . import services


class DashboardSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = services.get_dashboard_summary(user=request.user)
        return Response(data)


class MonthlyTrendsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        fact_type = request.query_params.get("fact_type", "ml_enforcement")
        metric = request.query_params.get("metric", "investigations_opened")
        # Cap months to prevent large queries
        months = min(int(request.query_params.get("months", 12)), 24)
        data = services.get_monthly_trends(
            fact_type, metric, months, user=request.user
        )
        return Response(data)


class AgencyComplianceView(APIView):
    # Only national admins may see cross-agency compliance data
    permission_classes = [IsAuthenticated, IsNationalAdmin]

    def get(self, request):
        data = services.get_agency_compliance()
        return Response(data)


class NationalSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period_start = request.query_params.get("period_start")
        period_end = request.query_params.get("period_end")
        data = services.get_national_summary(
            period_start, period_end, user=request.user
        )
        return Response(data)

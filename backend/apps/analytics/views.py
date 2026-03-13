"""Analytics API endpoints including report generation."""
from django.http import HttpResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.permissions import IsNationalAdmin
from . import services
from .report_service import get_report_data, get_report_csv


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
        months = min(int(request.query_params.get("months", 12)), 24)
        data = services.get_monthly_trends(
            fact_type, metric, months, user=request.user
        )
        return Response(data)


class AgencyComplianceView(APIView):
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


class ReportDataView(APIView):
    """Dynamic report data — agency_admin and above only."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role not in ("national_admin", "agency_admin"):
            return Response(
                {"detail": "Reports are accessible to agency admins and above only."},
                status=403,
            )

        fact_type = request.query_params.get("fact_type", "ml_enforcement")
        raw_metrics = request.query_params.getlist("metrics")
        if not raw_metrics:
            raw_metrics = request.query_params.get("metrics", "").split(",")
        metrics = [m.strip() for m in raw_metrics if m.strip()]

        agency_id = request.query_params.get("agency_id")
        if user.role != "national_admin":
            agency_id = user.agency_id if user.agency else None

        data = get_report_data(
            fact_type=fact_type,
            metrics=metrics,
            agency_id=agency_id or None,
            period_start=request.query_params.get("period_start"),
            period_end=request.query_params.get("period_end"),
            sector_code=request.query_params.get("sector_code"),
            predicate_offence_code=request.query_params.get("predicate_offence_code"),
            asset_type_code=request.query_params.get("asset_type_code"),
            risk_category_code=request.query_params.get("risk_category_code"),
            user=user,
        )
        return Response({"results": data, "count": len(data)})


class ReportExportView(APIView):
    """CSV export of report data."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role not in ("national_admin", "agency_admin"):
            return Response(
                {"detail": "Reports are accessible to agency admins and above only."},
                status=403,
            )

        fact_type = request.query_params.get("fact_type", "ml_enforcement")
        raw_metrics = request.query_params.getlist("metrics")
        if not raw_metrics:
            raw_metrics = request.query_params.get("metrics", "").split(",")
        metrics = [m.strip() for m in raw_metrics if m.strip()]

        agency_id = request.query_params.get("agency_id")
        if user.role != "national_admin":
            agency_id = user.agency_id if user.agency else None

        content, filename = get_report_csv(
            fact_type=fact_type,
            metrics=metrics,
            agency_id=agency_id or None,
            period_start=request.query_params.get("period_start"),
            period_end=request.query_params.get("period_end"),
            sector_code=request.query_params.get("sector_code"),
            predicate_offence_code=request.query_params.get("predicate_offence_code"),
            asset_type_code=request.query_params.get("asset_type_code"),
            risk_category_code=request.query_params.get("risk_category_code"),
            user=user,
        )
        response = HttpResponse(content, content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

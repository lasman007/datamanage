"""Analytics services: dashboard summary, trends, compliance, national summary."""
from django.db.models import Sum
from apps.submissions.models import Submission
from apps.dimensions.models import DimAgency, DimMonth
from apps.warehouse.models import FactMLEnforcement, FactSTRStatistics, FactAssetRecovery


def get_dashboard_summary(user=None):
    """Dashboard summary stats. Scoped to user's agency if not national_admin."""
    is_national_admin = user and user.role == "national_admin"
    user_agency = user.agency if user else None

    qs = Submission.objects.all()
    if not is_national_admin and user_agency:
        qs = qs.filter(agency=user_agency)

    total = qs.count()
    approved = qs.filter(status="approved").count()
    pending = qs.filter(status__in=["submitted", "under_review"]).count()
    rejected = qs.filter(status="rejected").count()

    if is_national_admin:
        # National admin: show how many agencies are reporting out of all active agencies
        agencies_reporting = (
            Submission.objects.filter(status="approved")
            .values("agency")
            .distinct()
            .count()
        )
        total_agencies = DimAgency.objects.filter(is_active=True).count()
        compliance_rate = (
            round(agencies_reporting / total_agencies * 100, 1) if total_agencies else 0
        )
    else:
        # Non-admin: compliance rate based on their own agency's submissions only
        agency_approved = qs.filter(status="approved").count()
        agency_total = qs.exclude(status="draft").count()
        agencies_reporting = 1 if agency_approved > 0 else 0
        total_agencies = 1
        compliance_rate = (
            round(agency_approved / agency_total * 100, 1) if agency_total else 0
        )

    latest_month = DimMonth.objects.filter(is_active=True).order_by("-year", "-month").first()

    return {
        "total_submissions": total,
        "approved_submissions": approved,
        "pending_submissions": pending,
        "rejected_submissions": rejected,
        "agencies_reporting": agencies_reporting,
        "total_agencies": total_agencies,
        "compliance_rate": compliance_rate,
        "current_period": latest_month.code if latest_month else "",
    }


def get_monthly_trends(fact_type, metric, months=12, user=None):
    """Get monthly trend data for a specific metric."""
    recent_months = DimMonth.objects.filter(is_active=True).order_by(
        "-year", "-month"
    )[:months]

    results = []
    for month in reversed(list(recent_months)):
        value = 0
        if fact_type == "ml_enforcement":
            qs = FactMLEnforcement.objects.filter(reporting_month=month)
            if user and user.role != "national_admin" and user.agency:
                qs = qs.filter(agency=user.agency)
            agg = qs.aggregate(total=Sum(metric))
            value = agg["total"] or 0
        elif fact_type == "str_statistics":
            qs = FactSTRStatistics.objects.filter(reporting_month=month)
            if user and user.role != "national_admin" and user.agency:
                qs = qs.filter(agency=user.agency)
            agg = qs.aggregate(total=Sum(metric))
            value = agg["total"] or 0
        elif fact_type == "asset_recovery":
            qs = FactAssetRecovery.objects.filter(reporting_month=month)
            if user and user.role != "national_admin" and user.agency:
                qs = qs.filter(agency=user.agency)
            agg = qs.aggregate(total=Sum(metric))
            value = agg["total"] or 0

        results.append({
            "month": month.code,
            "value": float(value),
            "label": month.name,
        })

    return results


def get_agency_compliance():
    """Get compliance stats per agency."""
    agencies = DimAgency.objects.filter(is_active=True)
    results = []
    for agency in agencies:
        subs = Submission.objects.filter(agency=agency)
        submitted = subs.filter(status__in=["submitted", "under_review", "approved"]).count()
        approved = subs.filter(status="approved").count()
        rejected = subs.filter(status="rejected").count()
        pending = subs.filter(status__in=["submitted", "under_review"]).count()
        total = submitted + rejected
        rate = round(approved / total * 100, 1) if total else 0

        results.append({
            "agency_code": agency.code,
            "agency_name": agency.name,
            "submitted": submitted,
            "approved": approved,
            "rejected": rejected,
            "pending": pending,
            "compliance_rate": rate,
        })
    return results


def get_national_summary(period_start=None, period_end=None):
    """Aggregated national summary across all approved data."""
    ml_qs = FactMLEnforcement.objects.all()
    str_qs = FactSTRStatistics.objects.all()
    ar_qs = FactAssetRecovery.objects.all()

    if period_start:
        ml_qs = ml_qs.filter(reporting_month__code__gte=period_start)
        str_qs = str_qs.filter(reporting_month__code__gte=period_start)
        ar_qs = ar_qs.filter(reporting_month__code__gte=period_start)
    if period_end:
        ml_qs = ml_qs.filter(reporting_month__code__lte=period_end)
        str_qs = str_qs.filter(reporting_month__code__lte=period_end)
        ar_qs = ar_qs.filter(reporting_month__code__lte=period_end)

    ml_agg = ml_qs.aggregate(
        total_investigations=Sum("investigations_opened"),
        total_prosecutions=Sum("prosecutions_initiated"),
        total_convictions=Sum("convictions"),
    )
    str_agg = str_qs.aggregate(
        total_strs_received=Sum("strs_received"),
    )
    ar_agg = ar_qs.aggregate(
        total_assets_frozen_value=Sum("assets_frozen_value_ngn"),
        total_assets_recovered_value=Sum("assets_confiscated_value_ngn"),
    )

    # Calculate disseminated STRs correctly as two separate aggregates
    total_diss_lea = str_qs.aggregate(v=Sum("strs_disseminated_lea"))["v"] or 0
    total_diss_fiu = str_qs.aggregate(v=Sum("strs_disseminated_fiu"))["v"] or 0

    return {
        "total_investigations": ml_agg["total_investigations"] or 0,
        "total_prosecutions": ml_agg["total_prosecutions"] or 0,
        "total_convictions": ml_agg["total_convictions"] or 0,
        "total_strs_received": str_agg["total_strs_received"] or 0,
        "total_strs_disseminated": total_diss_lea + total_diss_fiu,
        "total_assets_frozen_value": float(ar_agg["total_assets_frozen_value"] or 0),
        "total_assets_recovered_value": float(ar_agg["total_assets_recovered_value"] or 0),
        "period_start": period_start or "",
        "period_end": period_end or "",
    }

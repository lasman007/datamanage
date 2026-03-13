"""Report service: dynamic filtered statistics for the report module."""
from django.db.models import Sum, Q
from apps.warehouse.models import (
    FactMLEnforcement, FactSTRStatistics, FactAssetRecovery,
    FactRegisteredEntities, FactInspections, FactInfractions,
    FactSanctions, FactUnlicensedEntities,
)
from apps.dimensions.models import DimMonth, DimAgency


def _apply_base_filters(qs, agency_id=None, period_start=None, period_end=None):
    """Apply common agency and period filters to a queryset."""
    if agency_id:
        qs = qs.filter(agency_id=agency_id)
    if period_start:
        qs = qs.filter(reporting_month__code__gte=period_start)
    if period_end:
        qs = qs.filter(reporting_month__code__lte=period_end)
    return qs


def get_report_data(
    fact_type,
    metrics,
    agency_id=None,
    period_start=None,
    period_end=None,
    sector_code=None,
    predicate_offence_code=None,
    asset_type_code=None,
    risk_category_code=None,
    user=None,
):
    """
    Generate dynamic report data broken down by month.
    Returns list of rows, each representing one month's aggregated data.
    """
    # Enforce agency scoping for non-national-admin users
    if user and user.role != "national_admin":
        agency_id = user.agency_id if user.agency else None

    if fact_type == "ml_enforcement":
        return _ml_enforcement_report(
            metrics, agency_id, period_start, period_end,
            sector_code, predicate_offence_code,
        )
    elif fact_type == "str_statistics":
        return _str_statistics_report(
            metrics, agency_id, period_start, period_end,
            sector_code, risk_category_code,
        )
    elif fact_type == "asset_recovery":
        return _asset_recovery_report(
            metrics, agency_id, period_start, period_end,
            predicate_offence_code, asset_type_code,
        )
    elif fact_type == "supervisory_statistics":
        return _supervisory_report(
            metrics, agency_id, period_start, period_end, sector_code,
        )
    return []


def _ml_enforcement_report(
    metrics, agency_id, period_start, period_end,
    sector_code, predicate_offence_code,
):
    VALID_METRICS = {
        "investigations_opened", "investigations_closed",
        "prosecutions_initiated", "prosecutions_completed",
        "convictions", "acquittals", "cases_pending",
        "sanctions_applied", "total_fines_ngn",
    }
    metrics = [m for m in metrics if m in VALID_METRICS] or ["investigations_opened"]

    qs = FactMLEnforcement.objects.select_related("reporting_month", "agency")
    qs = _apply_base_filters(qs, agency_id, period_start, period_end)
    if sector_code:
        qs = qs.filter(sector__code=sector_code)
    if predicate_offence_code:
        qs = qs.filter(predicate_offence__code=predicate_offence_code)

    agg_kwargs = {m: Sum(m) for m in metrics}
    rows = (
        qs.values(
            "reporting_month__code",
            "reporting_month__name",
            "agency__name",
            "agency__abbreviation",
        )
        .annotate(**agg_kwargs)
        .order_by("reporting_month__code")
    )

    return [
        {
            "month_code": r["reporting_month__code"],
            "month_name": r["reporting_month__name"],
            "agency_name": r["agency__name"],
            "agency_abbreviation": r["agency__abbreviation"],
            **{m: r[m] or 0 for m in metrics},
        }
        for r in rows
    ]


def _str_statistics_report(
    metrics, agency_id, period_start, period_end,
    sector_code, risk_category_code,
):
    VALID_METRICS = {
        "strs_received", "strs_analyzed",
        "strs_disseminated_lea", "strs_disseminated_fiu",
        "intelligence_reports_produced", "feedback_to_reporters",
        "average_analysis_days",
    }
    metrics = [m for m in metrics if m in VALID_METRICS] or ["strs_received"]

    qs = FactSTRStatistics.objects.select_related("reporting_month", "agency")
    qs = _apply_base_filters(qs, agency_id, period_start, period_end)
    if sector_code:
        qs = qs.filter(sector__code=sector_code)
    if risk_category_code:
        qs = qs.filter(risk_category__code=risk_category_code)

    agg_kwargs = {m: Sum(m) for m in metrics}
    rows = (
        qs.values(
            "reporting_month__code",
            "reporting_month__name",
            "agency__name",
            "agency__abbreviation",
        )
        .annotate(**agg_kwargs)
        .order_by("reporting_month__code")
    )

    return [
        {
            "month_code": r["reporting_month__code"],
            "month_name": r["reporting_month__name"],
            "agency_name": r["agency__name"],
            "agency_abbreviation": r["agency__abbreviation"],
            **{m: r[m] or 0 for m in metrics},
        }
        for r in rows
    ]


def _asset_recovery_report(
    metrics, agency_id, period_start, period_end,
    predicate_offence_code, asset_type_code,
):
    VALID_METRICS = {
        "assets_frozen_count", "assets_frozen_value_ngn",
        "assets_seized_count", "assets_seized_value_ngn",
        "assets_confiscated_count", "assets_confiscated_value_ngn",
        "assets_returned_count", "assets_returned_value_ngn",
    }
    metrics = [m for m in metrics if m in VALID_METRICS] or ["assets_frozen_count"]

    qs = FactAssetRecovery.objects.select_related("reporting_month", "agency")
    qs = _apply_base_filters(qs, agency_id, period_start, period_end)
    if predicate_offence_code:
        qs = qs.filter(predicate_offence__code=predicate_offence_code)
    if asset_type_code:
        qs = qs.filter(asset_type__code=asset_type_code)

    agg_kwargs = {m: Sum(m) for m in metrics}
    rows = (
        qs.values(
            "reporting_month__code",
            "reporting_month__name",
            "agency__name",
            "agency__abbreviation",
        )
        .annotate(**agg_kwargs)
        .order_by("reporting_month__code")
    )

    return [
        {
            "month_code": r["reporting_month__code"],
            "month_name": r["reporting_month__name"],
            "agency_name": r["agency__name"],
            "agency_abbreviation": r["agency__abbreviation"],
            **{m: float(r[m] or 0) for m in metrics},
        }
        for r in rows
    ]


def _supervisory_report(
    metrics, agency_id, period_start, period_end, sector_code,
):
    SUPERVISORY_METRIC_MAP = {
        "total_registered_entities": FactRegisteredEntities,
        "high_risk_entities": FactRegisteredEntities,
        "medium_risk_entities": FactRegisteredEntities,
        "low_risk_entities": FactRegisteredEntities,
        "total_entities_inspected": FactInspections,
        "high_risk_entities_inspected": FactInspections,
        "medium_risk_entities_inspected": FactInspections,
        "low_risk_entities_inspected": FactInspections,
        "infractions_count": FactInfractions,
        "sanctions_count": FactSanctions,
        "unlicensed_entities_detected": FactUnlicensedEntities,
        "cases_escalated_to_lea": FactUnlicensedEntities,
    }
    metrics = [m for m in metrics if m in SUPERVISORY_METRIC_MAP] or ["total_registered_entities"]

    # Group metrics by their source model
    model_metrics = {}
    for m in metrics:
        model = SUPERVISORY_METRIC_MAP[m]
        model_metrics.setdefault(model, []).append(m)

    # Collect month/agency combinations first
    month_agency_data = {}

    for model, model_metric_list in model_metrics.items():
        qs = model.objects.select_related("reporting_month", "agency")
        qs = _apply_base_filters(qs, agency_id, period_start, period_end)
        if sector_code and hasattr(model, "sector"):
            qs = qs.filter(sector__code=sector_code)

        agg_kwargs = {m: Sum(m) for m in model_metric_list}
        rows = (
            qs.values(
                "reporting_month__code",
                "reporting_month__name",
                "agency__name",
                "agency__abbreviation",
            )
            .annotate(**agg_kwargs)
            .order_by("reporting_month__code")
        )

        for r in rows:
            key = (r["reporting_month__code"], r["agency__abbreviation"])
            if key not in month_agency_data:
                month_agency_data[key] = {
                    "month_code": r["reporting_month__code"],
                    "month_name": r["reporting_month__name"],
                    "agency_name": r["agency__name"],
                    "agency_abbreviation": r["agency__abbreviation"],
                }
            for m in model_metric_list:
                month_agency_data[key][m] = r[m] or 0

    # Fill any missing metrics with 0
    result = []
    for row in sorted(month_agency_data.values(), key=lambda x: x["month_code"]):
        for m in metrics:
            row.setdefault(m, 0)
        result.append(row)

    return result


def get_report_csv(fact_type, metrics, **filters):
    """Generate CSV content for report export."""
    import csv
    import io

    rows = get_report_data(fact_type, metrics, **filters)
    if not rows:
        return "No data available for the selected filters.\n", "report.csv"

    output = io.StringIO()
    fieldnames = list(rows[0].keys())
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

    filename = f"{fact_type}_report.csv"
    return output.getvalue(), filename

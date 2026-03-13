"""ETL loaders: promote validated staging data into fact tables."""
from apps.dimensions.models import (
    DimSector, DimPredicateOffence, DimMLClassification,
    DimRiskCategory, DimAssetType,
)
from apps.submissions.models import (
    StagingMLEnforcement, StagingSTRStatistics, StagingAssetRecovery,
)
from .models import FactMLEnforcement, FactSTRStatistics, FactAssetRecovery


def _resolve_dim(model, code):
    """Resolve a dimension code to its PK."""
    return model.objects.get(code=code)


class BaseETLLoader:
    """Base class for ETL loaders."""
    fact_type = ""

    def load(self, submission):
        """Load staging data into fact table, replacing any existing version."""
        raise NotImplementedError


class MLEnforcementLoader(BaseETLLoader):
    fact_type = "ml_enforcement"

    def load(self, submission):
        # Delete existing facts for this submission's agency/month/fact_type
        FactMLEnforcement.objects.filter(
            agency=submission.agency,
            reporting_month=submission.reporting_month,
        ).delete()

        rows = StagingMLEnforcement.objects.filter(submission=submission)
        facts = []
        for row in rows:
            facts.append(FactMLEnforcement(
                submission=submission,
                agency=submission.agency,
                reporting_month=submission.reporting_month,
                version=submission.version,
                sector=_resolve_dim(DimSector, row.sector_code),
                predicate_offence=_resolve_dim(DimPredicateOffence, row.predicate_offence_code),
                ml_classification=_resolve_dim(DimMLClassification, row.ml_classification_code),
                investigations_opened=row.investigations_opened,
                investigations_closed=row.investigations_closed,
                prosecutions_initiated=row.prosecutions_initiated,
                prosecutions_completed=row.prosecutions_completed,
                convictions=row.convictions,
                acquittals=row.acquittals,
                cases_pending=row.cases_pending,
                sanctions_applied=row.sanctions_applied,
                total_fines_ngn=row.total_fines_ngn,
            ))
        FactMLEnforcement.objects.bulk_create(facts)
        return len(facts)


class STRStatisticsLoader(BaseETLLoader):
    fact_type = "str_statistics"

    def load(self, submission):
        FactSTRStatistics.objects.filter(
            agency=submission.agency,
            reporting_month=submission.reporting_month,
        ).delete()

        rows = StagingSTRStatistics.objects.filter(submission=submission)
        facts = []
        for row in rows:
            facts.append(FactSTRStatistics(
                submission=submission,
                agency=submission.agency,
                reporting_month=submission.reporting_month,
                version=submission.version,
                sector=_resolve_dim(DimSector, row.sector_code),
                risk_category=_resolve_dim(DimRiskCategory, row.risk_category_code),
                strs_received=row.strs_received,
                strs_analyzed=row.strs_analyzed,
                strs_disseminated_lea=row.strs_disseminated_lea,
                strs_disseminated_fiu=row.strs_disseminated_fiu,
                intelligence_reports_produced=row.intelligence_reports_produced,
                feedback_to_reporters=row.feedback_to_reporters,
                average_analysis_days=row.average_analysis_days,
            ))
        FactSTRStatistics.objects.bulk_create(facts)
        return len(facts)


class AssetRecoveryLoader(BaseETLLoader):
    fact_type = "asset_recovery"

    def load(self, submission):
        FactAssetRecovery.objects.filter(
            agency=submission.agency,
            reporting_month=submission.reporting_month,
        ).delete()

        rows = StagingAssetRecovery.objects.filter(submission=submission)
        facts = []
        for row in rows:
            facts.append(FactAssetRecovery(
                submission=submission,
                agency=submission.agency,
                reporting_month=submission.reporting_month,
                version=submission.version,
                predicate_offence=_resolve_dim(DimPredicateOffence, row.predicate_offence_code),
                asset_type=_resolve_dim(DimAssetType, row.asset_type_code),
                assets_frozen_count=row.assets_frozen_count,
                assets_frozen_value_ngn=row.assets_frozen_value_ngn,
                assets_seized_count=row.assets_seized_count,
                assets_seized_value_ngn=row.assets_seized_value_ngn,
                assets_confiscated_count=row.assets_confiscated_count,
                assets_confiscated_value_ngn=row.assets_confiscated_value_ngn,
                assets_returned_count=row.assets_returned_count,
                assets_returned_value_ngn=row.assets_returned_value_ngn,
            ))
        FactAssetRecovery.objects.bulk_create(facts)
        return len(facts)


class ETLRegistry:
    """Registry of ETL loaders by fact type."""
    _loaders = {
        "ml_enforcement": MLEnforcementLoader(),
        "str_statistics": STRStatisticsLoader(),
        "asset_recovery": AssetRecoveryLoader(),
    }

    @classmethod
    def load(cls, submission):
        loader = cls._loaders.get(submission.fact_type)
        if not loader:
            raise ValueError(f"No ETL loader for fact_type '{submission.fact_type}'")
        return loader.load(submission)

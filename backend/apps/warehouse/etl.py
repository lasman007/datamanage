"""ETL loaders: promote validated staging data into fact tables."""
from apps.dimensions.models import (
    DimSector, DimPredicateOffence, DimMLClassification,
    DimRiskCategory, DimAssetType, DimInfractionCategory, DimSanctionType,
)
from apps.submissions.models import (
    StagingMLEnforcement, StagingSTRStatistics, StagingAssetRecovery,
    StagingRegisteredEntities, StagingInspections, StagingInfractions,
    StagingSanctions, StagingUnlicensedEntities, StagingOutreachTraining,
    StagingFitProperTests, StagingSupervisoryInfoExchange,
)
from .models import (
    FactMLEnforcement, FactSTRStatistics, FactAssetRecovery,
    FactRegisteredEntities, FactInspections, FactInfractions,
    FactSanctions, FactUnlicensedEntities, FactOutreachTraining,
    FactFitProperTests, FactSupervisoryInfoExchange,
)


def _resolve_dim(model, code):
    """Resolve a dimension code to its instance."""
    return model.objects.get(code=code)


class BaseETLLoader:
    fact_type = ""

    def load(self, submission):
        raise NotImplementedError


# ── Existing loaders ─────────────────────────────────────────────

class MLEnforcementLoader(BaseETLLoader):
    fact_type = "ml_enforcement"

    def load(self, submission):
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


# ── Supervisory loader ────────────────────────────────────────────

class SupervisoryStatisticsLoader(BaseETLLoader):
    fact_type = "supervisory_statistics"

    def load(self, submission):
        # Delete all existing supervisory facts for this agency/month
        for model in [
            FactRegisteredEntities, FactInspections, FactInfractions,
            FactSanctions, FactUnlicensedEntities, FactOutreachTraining,
            FactFitProperTests, FactSupervisoryInfoExchange,
        ]:
            model.objects.filter(
                agency=submission.agency,
                reporting_month=submission.reporting_month,
            ).delete()

        total_loaded = 0
        base = dict(
            submission=submission,
            agency=submission.agency,
            reporting_month=submission.reporting_month,
            version=submission.version,
        )

        # Registered entities
        facts = [
            FactRegisteredEntities(
                **base,
                sector=_resolve_dim(DimSector, row.sector_code),
                total_registered_entities=row.total_registered_entities,
                high_risk_entities=row.high_risk_entities,
                medium_risk_entities=row.medium_risk_entities,
                low_risk_entities=row.low_risk_entities,
            )
            for row in StagingRegisteredEntities.objects.filter(submission=submission)
        ]
        FactRegisteredEntities.objects.bulk_create(facts)
        total_loaded += len(facts)

        # Inspections
        facts = [
            FactInspections(
                **base,
                sector=_resolve_dim(DimSector, row.sector_code),
                inspection_type=row.inspection_type,
                high_risk_entities_inspected=row.high_risk_entities_inspected,
                medium_risk_entities_inspected=row.medium_risk_entities_inspected,
                low_risk_entities_inspected=row.low_risk_entities_inspected,
                total_entities_inspected=row.total_entities_inspected,
            )
            for row in StagingInspections.objects.filter(submission=submission)
        ]
        FactInspections.objects.bulk_create(facts)
        total_loaded += len(facts)

        # Infractions
        facts = [
            FactInfractions(
                **base,
                sector=_resolve_dim(DimSector, row.sector_code),
                infraction_category=_resolve_dim(DimInfractionCategory, row.infraction_category_code),
                infractions_count=row.infractions_count,
            )
            for row in StagingInfractions.objects.filter(submission=submission)
        ]
        FactInfractions.objects.bulk_create(facts)
        total_loaded += len(facts)

        # Sanctions
        facts = [
            FactSanctions(
                **base,
                sector=_resolve_dim(DimSector, row.sector_code),
                sanction_type=_resolve_dim(DimSanctionType, row.sanction_type_code),
                sanctions_count=row.sanctions_count,
                total_monetary_amount=row.total_monetary_amount,
            )
            for row in StagingSanctions.objects.filter(submission=submission)
        ]
        FactSanctions.objects.bulk_create(facts)
        total_loaded += len(facts)

        # Unlicensed entities
        facts = [
            FactUnlicensedEntities(
                **base,
                sector=_resolve_dim(DimSector, row.sector_code),
                unlicensed_entities_detected=row.unlicensed_entities_detected,
                cases_escalated_to_lea=row.cases_escalated_to_lea,
                ongoing_prosecution_cases=row.ongoing_prosecution_cases,
            )
            for row in StagingUnlicensedEntities.objects.filter(submission=submission)
        ]
        FactUnlicensedEntities.objects.bulk_create(facts)
        total_loaded += len(facts)

        # Outreach & training (no sector FK — stored as code string)
        facts = [
            FactOutreachTraining(
                **base,
                sector_code=row.sector_code,
                training_type=row.training_type,
                training_sessions_conducted=row.training_sessions_conducted,
                total_participants=row.total_participants,
                high_risk_entities_participants=row.high_risk_entities_participants,
                medium_risk_entities_participants=row.medium_risk_entities_participants,
                low_risk_entities_participants=row.low_risk_entities_participants,
            )
            for row in StagingOutreachTraining.objects.filter(submission=submission)
        ]
        FactOutreachTraining.objects.bulk_create(facts)
        total_loaded += len(facts)

        # Fit & proper tests
        facts = [
            FactFitProperTests(
                **base,
                request_type=row.request_type,
                requests_received=row.requests_received,
                requests_responded=row.requests_responded,
                pending_requests=row.pending_requests,
            )
            for row in StagingFitProperTests.objects.filter(submission=submission)
        ]
        FactFitProperTests.objects.bulk_create(facts)
        total_loaded += len(facts)

        # Supervisory info exchange
        facts = [
            FactSupervisoryInfoExchange(
                **base,
                jurisdiction_type=row.jurisdiction_type,
                requests_sent=row.requests_sent,
                requests_received=row.requests_received,
                requests_responded=row.requests_responded,
            )
            for row in StagingSupervisoryInfoExchange.objects.filter(submission=submission)
        ]
        FactSupervisoryInfoExchange.objects.bulk_create(facts)
        total_loaded += len(facts)

        return total_loaded


# ── Registry ─────────────────────────────────────────────────────

class ETLRegistry:
    _loaders = {
        "ml_enforcement": MLEnforcementLoader(),
        "str_statistics": STRStatisticsLoader(),
        "asset_recovery": AssetRecoveryLoader(),
        "supervisory_statistics": SupervisoryStatisticsLoader(),
    }

    @classmethod
    def load(cls, submission):
        loader = cls._loaders.get(submission.fact_type)
        if not loader:
            raise ValueError(f"No ETL loader for fact_type '{submission.fact_type}'")
        return loader.load(submission)

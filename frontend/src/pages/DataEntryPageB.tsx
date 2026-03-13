import { useParams, useNavigate } from 'react-router-dom';
import { useSubmission } from '../hooks/useSubmissions';
import { useSectors, usePredicateOffences, useMLClassifications, useRiskCategories, useAssetTypes } from '../hooks/useDimensions';
import { DataEntryGrid } from '../components/submissions/DataEntryGrid';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { factTypeLabels } from '../utils/formatters';
import type { FactType } from '../types/submission';

function useFieldDefs(factType: FactType) {
  const { data: sectors } = useSectors();
  const { data: offences } = usePredicateOffences();
  const { data: mlClass } = useMLClassifications();
  const { data: riskCats } = useRiskCategories();
  const { data: assetTypes } = useAssetTypes();

  const sectorOpts = (sectors ?? []).map((s) => ({ code: s.code, name: s.name }));
  const offenceOpts = (offences ?? []).map((o) => ({ code: o.code, name: o.name }));
  const mlClassOpts = (mlClass ?? []).map((m) => ({ code: m.code, name: m.name }));
  const riskCatOpts = (riskCats ?? []).map((r) => ({ code: r.code, name: r.name }));
  const assetTypeOpts = (assetTypes ?? []).map((a) => ({ code: a.code, name: a.name }));

  if (factType === 'ml_enforcement') {
    return [
      { key: 'sector_code', label: 'Sector', type: 'select' as const, options: sectorOpts },
      { key: 'predicate_offence_code', label: 'Predicate Offence', type: 'select' as const, options: offenceOpts },
      { key: 'ml_classification_code', label: 'ML Classification', type: 'select' as const, options: mlClassOpts },
      { key: 'investigations_opened', label: 'Inv. Opened', type: 'number' as const },
      { key: 'investigations_closed', label: 'Inv. Closed', type: 'number' as const },
      { key: 'prosecutions_initiated', label: 'Pros. Initiated', type: 'number' as const },
      { key: 'prosecutions_completed', label: 'Pros. Completed', type: 'number' as const },
      { key: 'convictions', label: 'Convictions', type: 'number' as const },
      { key: 'acquittals', label: 'Acquittals', type: 'number' as const },
      { key: 'cases_pending', label: 'Cases Pending', type: 'number' as const },
      { key: 'sanctions_applied', label: 'Sanctions', type: 'number' as const },
      { key: 'total_fines_ngn', label: 'Fines (NGN)', type: 'number' as const },
    ];
  }
  if (factType === 'str_statistics') {
    return [
      { key: 'sector_code', label: 'Sector', type: 'select' as const, options: sectorOpts },
      { key: 'risk_category_code', label: 'Risk Category', type: 'select' as const, options: riskCatOpts },
      { key: 'strs_received', label: 'STRs Received', type: 'number' as const },
      { key: 'strs_analyzed', label: 'STRs Analyzed', type: 'number' as const },
      { key: 'strs_disseminated_lea', label: 'Diss. LEA', type: 'number' as const },
      { key: 'strs_disseminated_fiu', label: 'Diss. FIU', type: 'number' as const },
      { key: 'intelligence_reports_produced', label: 'Intel Reports', type: 'number' as const },
      { key: 'feedback_to_reporters', label: 'Feedback', type: 'number' as const },
      { key: 'average_analysis_days', label: 'Avg Days', type: 'number' as const },
    ];
  }
  // asset_recovery
  return [
    { key: 'predicate_offence_code', label: 'Predicate Offence', type: 'select' as const, options: offenceOpts },
    { key: 'asset_type_code', label: 'Asset Type', type: 'select' as const, options: assetTypeOpts },
    { key: 'assets_frozen_count', label: 'Frozen #', type: 'number' as const },
    { key: 'assets_frozen_value_ngn', label: 'Frozen Value', type: 'number' as const },
    { key: 'assets_seized_count', label: 'Seized #', type: 'number' as const },
    { key: 'assets_seized_value_ngn', label: 'Seized Value', type: 'number' as const },
    { key: 'assets_confiscated_count', label: 'Confiscated #', type: 'number' as const },
    { key: 'assets_confiscated_value_ngn', label: 'Confiscated Value', type: 'number' as const },
    { key: 'assets_returned_count', label: 'Returned #', type: 'number' as const },
    { key: 'assets_returned_value_ngn', label: 'Returned Value', type: 'number' as const },
  ];
}

export function DataEntryPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: submission, isLoading } = useSubmission(Number(id));
  const fields = useFieldDefs(submission?.fact_type ?? 'ml_enforcement');

  if (isLoading || !submission) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Data Entry</h1>
          <p className="text-gray-500">
            {submission.agency.abbreviation} - {factTypeLabels[submission.fact_type]} - {submission.reporting_month.name}
          </p>
        </div>
        <button className="btn-secondary" onClick={() => navigate(`/submissions/${submission.id}`)}>
          Back to Submission
        </button>
      </div>

      <div className="card">
        <DataEntryGrid
          submissionId={submission.id}
          factType={submission.fact_type}
          fields={fields}
          readOnly={submission.status !== 'draft'}
        />
      </div>
    </div>
  );
}

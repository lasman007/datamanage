import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { useSubmission } from '../hooks/useSubmissions';
import {
  useSectors, usePredicateOffences, useMLClassifications,
  useRiskCategories, useAssetTypes, useSanctionTypes, useInfractionCategories,
} from '../hooks/useDimensions';
import { DataEntryGrid } from '../components/submissions/DataEntryGrid';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { factTypeLabels } from '../utils/formatters';
import api from '../services/api';
import type { FactType } from '../types/submission';

// ── Standard fact type field definitions ──────────────────────────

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

// ── Supervisory tab definitions ───────────────────────────────────

type SupervisoryTab =
  | 'registered_entities'
  | 'inspections'
  | 'infractions'
  | 'sanctions'
  | 'unlicensed_entities'
  | 'outreach_training'
  | 'fit_proper_tests'
  | 'info_exchange';

const SUPERVISORY_TABS: Array<{ key: SupervisoryTab; label: string }> = [
  { key: 'registered_entities', label: 'Registered Entities' },
  { key: 'inspections', label: 'Inspections' },
  { key: 'infractions', label: 'Infractions' },
  { key: 'sanctions', label: 'Sanctions' },
  { key: 'unlicensed_entities', label: 'Unlicensed Entities' },
  { key: 'outreach_training', label: 'Outreach & Training' },
  { key: 'fit_proper_tests', label: 'Fit & Proper Tests' },
  { key: 'info_exchange', label: 'Info Exchange' },
];

function useSupervisoryFieldDefs(tab: SupervisoryTab) {
  const { data: sectors } = useSectors();
  const { data: sanctionTypes } = useSanctionTypes();
  const { data: infractionCategories } = useInfractionCategories();

  const sectorOpts = (sectors ?? []).map((s) => ({ code: s.code, name: s.name }));
  const sanctionTypeOpts = (sanctionTypes ?? []).map((s) => ({ code: s.code, name: s.name }));
  const infractionCatOpts = (infractionCategories ?? []).map((i) => ({ code: i.code, name: i.name }));

  const inspectionTypeOpts = [{ code: 'onsite', name: 'Onsite' }, { code: 'offsite', name: 'Offsite' }];
  const trainingTypeOpts = [{ code: 'in_person', name: 'In-Person' }, { code: 'virtual', name: 'Virtual' }];
  const requestTypeOpts = [{ code: 'incoming', name: 'Incoming' }, { code: 'outgoing', name: 'Outgoing' }];
  const jurisdictionTypeOpts = [{ code: 'domestic', name: 'Domestic' }, { code: 'foreign', name: 'Foreign' }];

  switch (tab) {
    case 'registered_entities':
      return [
        { key: 'sector_code', label: 'Sector', type: 'select' as const, options: sectorOpts },
        { key: 'total_registered_entities', label: 'Total Registered', type: 'number' as const },
        { key: 'high_risk_entities', label: 'High Risk', type: 'number' as const },
        { key: 'medium_risk_entities', label: 'Medium Risk', type: 'number' as const },
        { key: 'low_risk_entities', label: 'Low Risk', type: 'number' as const },
      ];
    case 'inspections':
      return [
        { key: 'sector_code', label: 'Sector', type: 'select' as const, options: sectorOpts },
        { key: 'inspection_type', label: 'Type', type: 'select' as const, options: inspectionTypeOpts },
        { key: 'high_risk_entities_inspected', label: 'High Risk Inspected', type: 'number' as const },
        { key: 'medium_risk_entities_inspected', label: 'Medium Risk Inspected', type: 'number' as const },
        { key: 'low_risk_entities_inspected', label: 'Low Risk Inspected', type: 'number' as const },
        { key: 'total_entities_inspected', label: 'Total Inspected', type: 'number' as const },
      ];
    case 'infractions':
      return [
        { key: 'sector_code', label: 'Sector', type: 'select' as const, options: sectorOpts },
        { key: 'infraction_category_code', label: 'Infraction Category', type: 'select' as const, options: infractionCatOpts },
        { key: 'infractions_count', label: 'Count', type: 'number' as const },
      ];
    case 'sanctions':
      return [
        { key: 'sector_code', label: 'Sector', type: 'select' as const, options: sectorOpts },
        { key: 'sanction_type_code', label: 'Sanction Type', type: 'select' as const, options: sanctionTypeOpts },
        { key: 'sanctions_count', label: 'Count', type: 'number' as const },
        { key: 'total_monetary_amount', label: 'Monetary Amount (NGN)', type: 'number' as const },
      ];
    case 'unlicensed_entities':
      return [
        { key: 'sector_code', label: 'Sector', type: 'select' as const, options: sectorOpts },
        { key: 'unlicensed_entities_detected', label: 'Detected', type: 'number' as const },
        { key: 'cases_escalated_to_lea', label: 'Escalated to LEA', type: 'number' as const },
        { key: 'ongoing_prosecution_cases', label: 'Ongoing Prosecution', type: 'number' as const },
      ];
    case 'outreach_training':
      return [
        { key: 'sector_code', label: 'Sector (optional)', type: 'text' as const },
        { key: 'training_type', label: 'Training Type', type: 'select' as const, options: trainingTypeOpts },
        { key: 'training_sessions_conducted', label: 'Sessions Conducted', type: 'number' as const },
        { key: 'total_participants', label: 'Total Participants', type: 'number' as const },
        { key: 'high_risk_entities_participants', label: 'High Risk Participants', type: 'number' as const },
        { key: 'medium_risk_entities_participants', label: 'Medium Risk Participants', type: 'number' as const },
        { key: 'low_risk_entities_participants', label: 'Low Risk Participants', type: 'number' as const },
      ];
    case 'fit_proper_tests':
      return [
        { key: 'request_type', label: 'Request Type', type: 'select' as const, options: requestTypeOpts },
        { key: 'requests_received', label: 'Received', type: 'number' as const },
        { key: 'requests_responded', label: 'Responded', type: 'number' as const },
        { key: 'pending_requests', label: 'Pending', type: 'number' as const },
      ];
    case 'info_exchange':
      return [
        { key: 'jurisdiction_type', label: 'Jurisdiction', type: 'select' as const, options: jurisdictionTypeOpts },
        { key: 'requests_sent', label: 'Sent', type: 'number' as const },
        { key: 'requests_received', label: 'Received', type: 'number' as const },
        { key: 'requests_responded', label: 'Responded', type: 'number' as const },
      ];
  }
}

// ── Supervisory tabbed data entry ──────────────────────────────────

function SupervisoryDataEntry({
  submissionId,
  readOnly,
}: {
  submissionId: number;
  readOnly: boolean;
}) {
  const [activeTab, setActiveTab] = useState<SupervisoryTab>('registered_entities');
  const fields = useSupervisoryFieldDefs(activeTab);

  // Each tab fetches its own staging rows via sub_table param
  const { data: rows, isLoading, refetch } = useQuery({
    queryKey: ['staging', submissionId, activeTab],
    queryFn: async () => {
      const { data } = await api.get(
        `/submissions/${submissionId}/staging/?sub_table=${activeTab}`
      );
      return data;
    },
  });

  return (
    <div>
      {/* Tab bar */}
      <div className="flex gap-1 mb-6 border-b overflow-x-auto">
        {SUPERVISORY_TABS.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-3 py-2 text-sm font-medium border-b-2 transition-colors whitespace-nowrap ${
              activeTab === tab.key
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="flex justify-center py-10"><LoadingSpinner size="md" /></div>
      ) : (
        <DataEntryGrid
          submissionId={submissionId}
          factType={'supervisory_statistics'}
          subTable={activeTab}
          fields={fields}
          readOnly={readOnly}
          initialRows={rows ?? []}
          onRowsChanged={refetch}
        />
      )}
    </div>
  );
}

// ── Main page ─────────────────────────────────────────────────────

export function DataEntryPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: submission, isLoading } = useSubmission(Number(id));
  const fields = useFieldDefs(submission?.fact_type as FactType ?? 'ml_enforcement');

  if (isLoading || !submission) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  const isSupervisory = submission.fact_type === 'supervisory_statistics';
  const readOnly = submission.status !== 'draft';

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Data Entry</h1>
          <p className="text-gray-500">
            {submission.agency.abbreviation} — {factTypeLabels[submission.fact_type]} — {submission.reporting_month.name}
          </p>
        </div>
        <button className="btn-secondary" onClick={() => navigate(`/submissions/${submission.id}`)}>
          Back to Submission
        </button>
      </div>

      <div className="card">
        {isSupervisory ? (
          <SupervisoryDataEntry submissionId={submission.id} readOnly={readOnly} />
        ) : (
          <DataEntryGrid
            submissionId={submission.id}
            factType={submission.fact_type}
            fields={fields}
            readOnly={readOnly}
          />
        )}
      </div>
    </div>
  );
}

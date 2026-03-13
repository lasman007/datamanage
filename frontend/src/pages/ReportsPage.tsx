import { useState, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useAuthStore } from '../store/authStore';
import {
  useSectors, useAgencies, usePredicateOffences,
  useAssetTypes, useRiskCategories,
} from '../hooks/useDimensions';
import { useMonths } from '../hooks/useDimensions';
import { formatNumber, formatCurrency } from '../utils/formatters';
import api from '../services/api';

// ── Metric definitions per fact type ─────────────────────────────

const FACT_TYPES = [
  { value: 'ml_enforcement', label: 'ML Enforcement' },
  { value: 'str_statistics', label: 'STR Statistics' },
  { value: 'asset_recovery', label: 'Asset Recovery' },
  { value: 'supervisory_statistics', label: 'Supervisory Statistics' },
];

const METRICS_BY_FACT_TYPE: Record<string, Array<{ value: string; label: string; isCurrency?: boolean }>> = {
  ml_enforcement: [
    { value: 'investigations_opened', label: 'Investigations Opened' },
    { value: 'investigations_closed', label: 'Investigations Closed' },
    { value: 'prosecutions_initiated', label: 'Prosecutions Initiated' },
    { value: 'prosecutions_completed', label: 'Prosecutions Completed' },
    { value: 'convictions', label: 'Convictions' },
    { value: 'acquittals', label: 'Acquittals' },
    { value: 'cases_pending', label: 'Cases Pending' },
    { value: 'sanctions_applied', label: 'Sanctions Applied' },
    { value: 'total_fines_ngn', label: 'Total Fines (NGN)', isCurrency: true },
  ],
  str_statistics: [
    { value: 'strs_received', label: 'STRs Received' },
    { value: 'strs_analyzed', label: 'STRs Analyzed' },
    { value: 'strs_disseminated_lea', label: 'Disseminated to LEA' },
    { value: 'strs_disseminated_fiu', label: 'Disseminated to FIU' },
    { value: 'intelligence_reports_produced', label: 'Intelligence Reports' },
    { value: 'feedback_to_reporters', label: 'Feedback to Reporters' },
    { value: 'average_analysis_days', label: 'Avg Analysis Days' },
  ],
  asset_recovery: [
    { value: 'assets_frozen_count', label: 'Assets Frozen (#)' },
    { value: 'assets_frozen_value_ngn', label: 'Assets Frozen (NGN)', isCurrency: true },
    { value: 'assets_seized_count', label: 'Assets Seized (#)' },
    { value: 'assets_seized_value_ngn', label: 'Assets Seized (NGN)', isCurrency: true },
    { value: 'assets_confiscated_count', label: 'Assets Confiscated (#)' },
    { value: 'assets_confiscated_value_ngn', label: 'Assets Confiscated (NGN)', isCurrency: true },
    { value: 'assets_returned_count', label: 'Assets Returned (#)' },
    { value: 'assets_returned_value_ngn', label: 'Assets Returned (NGN)', isCurrency: true },
  ],
  supervisory_statistics: [
    { value: 'total_registered_entities', label: 'Registered Entities' },
    { value: 'high_risk_entities', label: 'High Risk Entities' },
    { value: 'medium_risk_entities', label: 'Medium Risk Entities' },
    { value: 'low_risk_entities', label: 'Low Risk Entities' },
    { value: 'total_entities_inspected', label: 'Entities Inspected' },
    { value: 'high_risk_entities_inspected', label: 'High Risk Inspected' },
    { value: 'infractions_count', label: 'Infractions' },
    { value: 'sanctions_count', label: 'Sanctions' },
    { value: 'unlicensed_entities_detected', label: 'Unlicensed Detected' },
    { value: 'cases_escalated_to_lea', label: 'Escalated to LEA' },
  ],
};

// ── Types ─────────────────────────────────────────────────────────

interface ReportRow {
  month_code: string;
  month_name: string;
  agency_name: string;
  agency_abbreviation: string;
  [key: string]: string | number;
}

interface ReportFilters {
  fact_type: string;
  metrics: string[];
  agency_id: string;
  period_start: string;
  period_end: string;
  sector_code: string;
  predicate_offence_code: string;
  asset_type_code: string;
  risk_category_code: string;
}

// ── Helpers ───────────────────────────────────────────────────────

function buildQueryString(filters: ReportFilters): string {
  const params = new URLSearchParams();
  params.set('fact_type', filters.fact_type);
  filters.metrics.forEach((m) => params.append('metrics', m));
  if (filters.agency_id) params.set('agency_id', filters.agency_id);
  if (filters.period_start) params.set('period_start', filters.period_start);
  if (filters.period_end) params.set('period_end', filters.period_end);
  if (filters.sector_code) params.set('sector_code', filters.sector_code);
  if (filters.predicate_offence_code) params.set('predicate_offence_code', filters.predicate_offence_code);
  if (filters.asset_type_code) params.set('asset_type_code', filters.asset_type_code);
  if (filters.risk_category_code) params.set('risk_category_code', filters.risk_category_code);
  return params.toString();
}

function formatCellValue(value: string | number, metricKey: string, metrics: typeof METRICS_BY_FACT_TYPE[string]): string {
  const metricDef = metrics.find((m) => m.value === metricKey);
  if (metricDef?.isCurrency && typeof value === 'number') return formatCurrency(value);
  if (typeof value === 'number') return formatNumber(value);
  return String(value);
}

// ── Summary cards ─────────────────────────────────────────────────

function SummaryCards({ rows, selectedMetrics, metricDefs }: {
  rows: ReportRow[];
  selectedMetrics: string[];
  metricDefs: typeof METRICS_BY_FACT_TYPE[string];
}) {
  const totals = useMemo(() => {
    return selectedMetrics.map((m) => {
      const total = rows.reduce((sum, row) => sum + (Number(row[m]) || 0), 0);
      const def = metricDefs.find((d) => d.value === m);
      return { key: m, label: def?.label ?? m, total, isCurrency: def?.isCurrency };
    });
  }, [rows, selectedMetrics, metricDefs]);

  if (!totals.length) return null;

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 mb-6">
      {totals.map(({ key, label, total, isCurrency }) => (
        <div key={key} className="card p-4">
          <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">{label}</p>
          <p className="text-2xl font-bold text-gray-900">
            {isCurrency ? formatCurrency(total) : formatNumber(total)}
          </p>
        </div>
      ))}
    </div>
  );
}

// ── Main page ─────────────────────────────────────────────────────

export function ReportsPage() {
  const { user } = useAuthStore();
  const isNationalAdmin = user?.role === 'national_admin';

  // Dimension data
  const { data: months } = useMonths();
  const { data: agencies } = useAgencies();
  const { data: sectors } = useSectors();
  const { data: offences } = usePredicateOffences();
  const { data: assetTypes } = useAssetTypes();
  const { data: riskCats } = useRiskCategories();

  // Filter state
  const [filters, setFilters] = useState<ReportFilters>({
    fact_type: 'ml_enforcement',
    metrics: ['investigations_opened'],
    agency_id: '',
    period_start: '',
    period_end: '',
    sector_code: '',
    predicate_offence_code: '',
    asset_type_code: '',
    risk_category_code: '',
  });

  // Applied filters — only update when user clicks "Run Report"
  const [appliedFilters, setAppliedFilters] = useState<ReportFilters | null>(null);
  const [isExporting, setIsExporting] = useState(false);

  const availableMetrics = METRICS_BY_FACT_TYPE[filters.fact_type] ?? [];

  // When fact type changes, reset metrics to first available
  function handleFactTypeChange(ft: string) {
    const defaultMetric = METRICS_BY_FACT_TYPE[ft]?.[0]?.value ?? '';
    setFilters((f) => ({
      ...f,
      fact_type: ft,
      metrics: defaultMetric ? [defaultMetric] : [],
      sector_code: '',
      predicate_offence_code: '',
      asset_type_code: '',
      risk_category_code: '',
    }));
  }

  function toggleMetric(metric: string) {
    setFilters((f) => ({
      ...f,
      metrics: f.metrics.includes(metric)
        ? f.metrics.filter((m) => m !== metric)
        : [...f.metrics, metric],
    }));
  }

  // Report data query — only runs when appliedFilters is set
  const { data: reportData, isLoading, isFetching } = useQuery({
    queryKey: ['report', appliedFilters],
    queryFn: async () => {
      if (!appliedFilters) return null;
      const qs = buildQueryString(appliedFilters);
      const { data } = await api.get(`/analytics/reports/?${qs}`);
      return data;
    },
    enabled: !!appliedFilters,
  });

  const rows: ReportRow[] = reportData?.results ?? [];
  const appliedMetricDefs = METRICS_BY_FACT_TYPE[appliedFilters?.fact_type ?? filters.fact_type] ?? [];
  const appliedMetrics = appliedFilters?.metrics ?? [];

  async function handleExport() {
    if (!appliedFilters) return;
    setIsExporting(true);
    try {
      const qs = buildQueryString(appliedFilters);
      const response = await api.get(`/analytics/reports/export/?${qs}`, {
        responseType: 'blob',
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${appliedFilters.fact_type}_report.csv`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } finally {
      setIsExporting(false);
    }
  }

  const sortedMonths = [...(months ?? [])].sort((a, b) =>
    a.code.localeCompare(b.code)
  );

  // Contextual dimension filters per fact type
  const showSectorFilter = ['ml_enforcement', 'str_statistics', 'supervisory_statistics'].includes(filters.fact_type);
  const showOffenceFilter = ['ml_enforcement', 'asset_recovery'].includes(filters.fact_type);
  const showAssetTypeFilter = filters.fact_type === 'asset_recovery';
  const showRiskCatFilter = filters.fact_type === 'str_statistics';

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Reports</h1>
          <p className="text-gray-500 text-sm mt-1">
            Generate and export statistical reports with custom filters
          </p>
        </div>
        {appliedFilters && rows.length > 0 && (
          <button
            onClick={handleExport}
            disabled={isExporting}
            className="btn-primary flex items-center gap-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            {isExporting ? 'Exporting...' : 'Export CSV'}
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* ── Filter panel ── */}
        <div className="lg:col-span-1">
          <div className="card p-5 space-y-5">
            <h2 className="font-semibold text-gray-800 border-b pb-2">Filters</h2>

            {/* Fact type */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Data Type <span className="text-red-500">*</span>
              </label>
              <select
                value={filters.fact_type}
                onChange={(e) => handleFactTypeChange(e.target.value)}
                className="input-field"
              >
                {FACT_TYPES.map((ft) => (
                  <option key={ft.value} value={ft.value}>{ft.label}</option>
                ))}
              </select>
            </div>

            {/* Metrics selector */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Metrics <span className="text-red-500">*</span>
              </label>
              <div className="space-y-1.5 max-h-56 overflow-y-auto pr-1">
                {availableMetrics.map((m) => (
                  <label key={m.value} className="flex items-center gap-2 cursor-pointer group">
                    <input
                      type="checkbox"
                      checked={filters.metrics.includes(m.value)}
                      onChange={() => toggleMetric(m.value)}
                      className="rounded border-gray-300 text-primary-600"
                    />
                    <span className="text-sm text-gray-700 group-hover:text-gray-900">
                      {m.label}
                    </span>
                  </label>
                ))}
              </div>
            </div>

            {/* Agency filter — national admin only */}
            {isNationalAdmin && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Agency</label>
                <select
                  value={filters.agency_id}
                  onChange={(e) => setFilters((f) => ({ ...f, agency_id: e.target.value }))}
                  className="input-field"
                >
                  <option value="">All Agencies</option>
                  {(agencies ?? []).map((a) => (
                    <option key={a.id} value={a.id}>{a.abbreviation} — {a.name}</option>
                  ))}
                </select>
              </div>
            )}

            {/* Period filters */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">From Period</label>
              <select
                value={filters.period_start}
                onChange={(e) => setFilters((f) => ({ ...f, period_start: e.target.value }))}
                className="input-field"
              >
                <option value="">Earliest</option>
                {sortedMonths.map((m) => (
                  <option key={m.code} value={m.code}>{m.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">To Period</label>
              <select
                value={filters.period_end}
                onChange={(e) => setFilters((f) => ({ ...f, period_end: e.target.value }))}
                className="input-field"
              >
                <option value="">Latest</option>
                {sortedMonths.map((m) => (
                  <option key={m.code} value={m.code}>{m.name}</option>
                ))}
              </select>
            </div>

            {/* Contextual dimension filters */}
            {showSectorFilter && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Sector</label>
                <select
                  value={filters.sector_code}
                  onChange={(e) => setFilters((f) => ({ ...f, sector_code: e.target.value }))}
                  className="input-field"
                >
                  <option value="">All Sectors</option>
                  {(sectors ?? []).map((s) => (
                    <option key={s.code} value={s.code}>{s.name}</option>
                  ))}
                </select>
              </div>
            )}

            {showOffenceFilter && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Predicate Offence</label>
                <select
                  value={filters.predicate_offence_code}
                  onChange={(e) => setFilters((f) => ({ ...f, predicate_offence_code: e.target.value }))}
                  className="input-field"
                >
                  <option value="">All Offences</option>
                  {(offences ?? []).map((o) => (
                    <option key={o.code} value={o.code}>{o.name}</option>
                  ))}
                </select>
              </div>
            )}

            {showAssetTypeFilter && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Asset Type</label>
                <select
                  value={filters.asset_type_code}
                  onChange={(e) => setFilters((f) => ({ ...f, asset_type_code: e.target.value }))}
                  className="input-field"
                >
                  <option value="">All Asset Types</option>
                  {(assetTypes ?? []).map((a) => (
                    <option key={a.code} value={a.code}>{a.name}</option>
                  ))}
                </select>
              </div>
            )}

            {showRiskCatFilter && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Risk Category</label>
                <select
                  value={filters.risk_category_code}
                  onChange={(e) => setFilters((f) => ({ ...f, risk_category_code: e.target.value }))}
                  className="input-field"
                >
                  <option value="">All Risk Categories</option>
                  {(riskCats ?? []).map((r) => (
                    <option key={r.code} value={r.code}>{r.name}</option>
                  ))}
                </select>
              </div>
            )}

            {/* Run button */}
            <button
              onClick={() => setAppliedFilters({ ...filters })}
              disabled={!filters.metrics.length || isFetching}
              className="btn-primary w-full"
            >
              {isFetching ? 'Loading...' : 'Run Report'}
            </button>
          </div>
        </div>

        {/* ── Results panel ── */}
        <div className="lg:col-span-3">
          {/* Empty state */}
          {!appliedFilters && (
            <div className="card flex flex-col items-center justify-center py-20 text-center">
              <svg className="w-12 h-12 text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                  d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <p className="text-gray-500 font-medium">No report generated yet</p>
              <p className="text-gray-400 text-sm mt-1">
                Select your filters and click <strong>Run Report</strong>
              </p>
            </div>
          )}

          {/* Loading */}
          {isLoading && (
            <div className="card flex items-center justify-center py-20">
              <div className="w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin" />
            </div>
          )}

          {/* Results */}
          {!isLoading && appliedFilters && (
            <>
              {rows.length === 0 ? (
                <div className="card flex flex-col items-center justify-center py-16 text-center">
                  <p className="text-gray-500 font-medium">No data found</p>
                  <p className="text-gray-400 text-sm mt-1">
                    Try adjusting your filters or selecting a different period
                  </p>
                </div>
              ) : (
                <>
                  {/* Summary cards */}
                  <SummaryCards
                    rows={rows}
                    selectedMetrics={appliedMetrics}
                    metricDefs={appliedMetricDefs}
                  />

                  {/* Results info */}
                  <div className="flex items-center justify-between mb-3">
                    <p className="text-sm text-gray-500">
                      Showing <strong>{rows.length}</strong> row{rows.length !== 1 ? 's' : ''}
                      {appliedFilters.period_start || appliedFilters.period_end ? (
                        <span className="ml-1">
                          for period{' '}
                          <strong>
                            {appliedFilters.period_start || 'earliest'} →{' '}
                            {appliedFilters.period_end || 'latest'}
                          </strong>
                        </span>
                      ) : null}
                    </p>
                  </div>

                  {/* Data table */}
                  <div className="card p-0 overflow-hidden">
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="bg-gray-50 border-b">
                            <th className="text-left px-4 py-3 font-medium text-gray-600 whitespace-nowrap">
                              Period
                            </th>
                            {isNationalAdmin && (
                              <th className="text-left px-4 py-3 font-medium text-gray-600 whitespace-nowrap">
                                Agency
                              </th>
                            )}
                            {appliedMetrics.map((m) => {
                              const def = appliedMetricDefs.find((d) => d.value === m);
                              return (
                                <th
                                  key={m}
                                  className="text-right px-4 py-3 font-medium text-gray-600 whitespace-nowrap"
                                >
                                  {def?.label ?? m}
                                </th>
                              );
                            })}
                          </tr>
                        </thead>
                        <tbody>
                          {rows.map((row, idx) => (
                            <tr
                              key={idx}
                              className="border-b last:border-0 hover:bg-gray-50 transition-colors"
                            >
                              <td className="px-4 py-3 font-medium text-gray-800 whitespace-nowrap">
                                {row.month_name}
                              </td>
                              {isNationalAdmin && (
                                <td className="px-4 py-3 text-gray-600 whitespace-nowrap">
                                  {row.agency_abbreviation}
                                </td>
                              )}
                              {appliedMetrics.map((m) => (
                                <td key={m} className="px-4 py-3 text-right text-gray-800 whitespace-nowrap tabular-nums">
                                  {formatCellValue(row[m], m, appliedMetricDefs)}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                        {/* Totals row */}
                        <tfoot>
                          <tr className="bg-gray-50 border-t-2 font-semibold">
                            <td className="px-4 py-3 text-gray-700">Total</td>
                            {isNationalAdmin && <td className="px-4 py-3" />}
                            {appliedMetrics.map((m) => {
                              const total = rows.reduce((sum, row) => sum + (Number(row[m]) || 0), 0);
                              const def = appliedMetricDefs.find((d) => d.value === m);
                              return (
                                <td key={m} className="px-4 py-3 text-right text-gray-900 tabular-nums">
                                  {def?.isCurrency ? formatCurrency(total) : formatNumber(total)}
                                </td>
                              );
                            })}
                          </tr>
                        </tfoot>
                      </table>
                    </div>
                  </div>
                </>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

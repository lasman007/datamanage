import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { analyticsService } from '../services/analyticsService';
import { TrendLineChart } from '../components/charts/TrendLineChart';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';

const METRIC_OPTIONS: Record<string, Array<{ value: string; label: string }>> = {
  ml_enforcement: [
    { value: 'investigations_opened', label: 'Investigations Opened' },
    { value: 'prosecutions_initiated', label: 'Prosecutions Initiated' },
    { value: 'convictions', label: 'Convictions' },
    { value: 'total_fines_ngn', label: 'Total Fines (NGN)' },
  ],
  str_statistics: [
    { value: 'strs_received', label: 'STRs Received' },
    { value: 'strs_analyzed', label: 'STRs Analyzed' },
    { value: 'strs_disseminated_lea', label: 'Disseminated to LEAs' },
    { value: 'intelligence_reports_produced', label: 'Intelligence Reports' },
  ],
  asset_recovery: [
    { value: 'assets_frozen_value_ngn', label: 'Assets Frozen (NGN)' },
    { value: 'assets_seized_value_ngn', label: 'Assets Seized (NGN)' },
    { value: 'assets_confiscated_value_ngn', label: 'Assets Confiscated (NGN)' },
    { value: 'assets_returned_value_ngn', label: 'Assets Returned (NGN)' },
  ],
};

export function TrendsPage() {
  const [factType, setFactType] = useState('ml_enforcement');
  const [metric, setMetric] = useState('investigations_opened');
  const [months, setMonths] = useState(12);

  const { data: trendData, isLoading } = useQuery({
    queryKey: ['trends', factType, metric, months],
    queryFn: () => analyticsService.getMonthlyTrends(factType, metric, months),
  });

  const handleFactTypeChange = (ft: string) => {
    setFactType(ft);
    setMetric(METRIC_OPTIONS[ft]?.[0]?.value ?? '');
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Monthly Trends</h1>

      <div className="flex flex-wrap gap-3 mb-6">
        <select className="input-field w-auto" value={factType} onChange={(e) => handleFactTypeChange(e.target.value)}>
          <option value="ml_enforcement">ML Enforcement</option>
          <option value="str_statistics">STR Statistics</option>
          <option value="asset_recovery">Asset Recovery</option>
        </select>

        <select className="input-field w-auto" value={metric} onChange={(e) => setMetric(e.target.value)}>
          {(METRIC_OPTIONS[factType] ?? []).map((m) => (
            <option key={m.value} value={m.value}>{m.label}</option>
          ))}
        </select>

        <select className="input-field w-auto" value={months} onChange={(e) => setMonths(Number(e.target.value))}>
          <option value={6}>6 months</option>
          <option value={12}>12 months</option>
          <option value={24}>24 months</option>
        </select>
      </div>

      <div className="card">
        {isLoading ? (
          <div className="flex justify-center py-20"><LoadingSpinner /></div>
        ) : trendData && trendData.length > 0 ? (
          <TrendLineChart data={trendData} dataKey="value" xKey="month" height={400} />
        ) : (
          <p className="text-gray-400 text-sm text-center py-20">No trend data available for the selected criteria</p>
        )}
      </div>
    </div>
  );
}

import { useQuery } from '@tanstack/react-query';
import { analyticsService } from '../services/analyticsService';
import { StatCard } from '../components/ui/StatCard';
import { SectorBarChart } from '../components/charts/SectorBarChart';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { formatNumber, formatCurrency } from '../utils/formatters';
import { useAuth } from '../hooks/useAuth';

export function AnalyticsPage() {
  const { isNationalAdmin } = useAuth();

  const { data: summary, isLoading } = useQuery({
    queryKey: ['national-summary'],
    queryFn: () => analyticsService.getNationalSummary(),
  });

  // Only fetch compliance data if user is national admin
  const { data: compliance } = useQuery({
    queryKey: ['agency-compliance'],
    queryFn: analyticsService.getAgencyCompliance,
    enabled: isNationalAdmin,
  });

  if (isLoading) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  const complianceChartData = (compliance ?? []).map((a) => ({
    agency_name: a.agency_code,
    approved: a.approved,
    pending: a.pending,
    rejected: a.rejected,
  }));

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">
        {isNationalAdmin ? 'National Analytics' : 'Agency Analytics'}
      </h1>

      {/* Summary stat cards — scoped to agency for non-admins by the backend */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard
          title="Total Investigations"
          value={formatNumber(summary?.total_investigations ?? 0)}
        />
        <StatCard
          title="Total Prosecutions"
          value={formatNumber(summary?.total_prosecutions ?? 0)}
        />
        <StatCard
          title="Total Convictions"
          value={formatNumber(summary?.total_convictions ?? 0)}
        />
        <StatCard
          title="STRs Received"
          value={formatNumber(summary?.total_strs_received ?? 0)}
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        <StatCard
          title="Assets Frozen (Value)"
          value={formatCurrency(summary?.total_assets_frozen_value ?? 0)}
        />
        <StatCard
          title="Assets Recovered (Value)"
          value={formatCurrency(summary?.total_assets_recovered_value ?? 0)}
        />
      </div>

      {/* Agency compliance section — national admin only */}
      {isNationalAdmin && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card">
            <h3 className="font-semibold mb-4">Agency Submissions (Approved)</h3>
            {complianceChartData.length > 0 ? (
              <SectorBarChart
                data={complianceChartData}
                dataKey="approved"
                nameKey="agency_name"
                height={300}
              />
            ) : (
              <p className="text-gray-400 text-sm text-center py-10">No data available</p>
            )}
          </div>

          <div className="card">
            <h3 className="font-semibold mb-4">Agency Compliance Rates</h3>
            <div className="space-y-3">
              {(compliance ?? []).map((a) => (
                <div key={a.agency_code} className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium">{a.agency_name}</p>
                    <p className="text-xs text-gray-500">
                      {a.approved} approved / {a.submitted} submitted
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-24 h-2 bg-gray-200 rounded-full">
                      <div
                        className="h-2 bg-primary-500 rounded-full"
                        style={{ width: `${Math.min(a.compliance_rate, 100)}%` }}
                      />
                    </div>
                    <span className="text-sm font-medium w-12 text-right">
                      {a.compliance_rate}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

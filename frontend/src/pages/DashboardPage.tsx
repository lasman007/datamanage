import { useQuery } from '@tanstack/react-query';
import { analyticsService } from '../services/analyticsService';
import { submissionService } from '../services/submissionService';
import { StatCard } from '../components/ui/StatCard';
import { StatusBadge } from '../components/ui/StatusBadge';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { TrendLineChart } from '../components/charts/TrendLineChart';
import { formatNumber, formatCurrency, formatDate, factTypeLabels } from '../utils/formatters';
import { useAuth } from '../hooks/useAuth';
import { useNavigate } from 'react-router-dom';

export function DashboardPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const { data: summary, isLoading } = useQuery({
    queryKey: ['dashboard-summary'],
    queryFn: analyticsService.getDashboardSummary,
  });

  const { data: recentSubmissions } = useQuery({
    queryKey: ['submissions', { page_size: '5' }],
    queryFn: () => submissionService.list({ page_size: '5' }),
  });

  const { data: trendData } = useQuery({
    queryKey: ['trends', 'ml_enforcement', 'investigations_opened'],
    queryFn: () => analyticsService.getMonthlyTrends('ml_enforcement', 'investigations_opened', 6),
  });

  if (isLoading) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-gray-500 text-sm">
          Welcome back, {user?.first_name || user?.username}
          {summary?.current_period && ` | Current period: ${summary.current_period}`}
        </p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard
          title="Total Submissions"
          value={formatNumber(summary?.total_submissions ?? 0)}
          subtitle="All time"
        />
        <StatCard
          title="Approved"
          value={formatNumber(summary?.approved_submissions ?? 0)}
          subtitle="Processed successfully"
        />
        <StatCard
          title="Pending Review"
          value={formatNumber(summary?.pending_submissions ?? 0)}
          subtitle="Awaiting action"
        />
        <StatCard
          title="Compliance Rate"
          value={`${summary?.compliance_rate ?? 0}%`}
          subtitle={`${summary?.agencies_reporting ?? 0} of ${summary?.total_agencies ?? 0} agencies`}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Trend chart */}
        <div className="card">
          <h3 className="font-semibold mb-4">ML Investigations Trend (6 months)</h3>
          {trendData && trendData.length > 0 ? (
            <TrendLineChart data={trendData} dataKey="value" xKey="month" height={250} />
          ) : (
            <p className="text-gray-400 text-sm py-10 text-center">No trend data available</p>
          )}
        </div>

        {/* Recent submissions */}
        <div className="card">
          <h3 className="font-semibold mb-4">Recent Submissions</h3>
          {recentSubmissions?.results && recentSubmissions.results.length > 0 ? (
            <div className="space-y-3">
              {recentSubmissions.results.map((s) => (
                <div
                  key={s.id}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg cursor-pointer hover:bg-gray-100"
                  onClick={() => navigate(`/submissions/${s.id}`)}
                >
                  <div>
                    <p className="text-sm font-medium">{s.agency.abbreviation} - {factTypeLabels[s.fact_type]}</p>
                    <p className="text-xs text-gray-500">{s.reporting_month.name}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <StatusBadge status={s.status} />
                    <span className="text-xs text-gray-400">{formatDate(s.created_at)}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-400 text-sm py-10 text-center">No submissions yet</p>
          )}
        </div>
      </div>
    </div>
  );
}

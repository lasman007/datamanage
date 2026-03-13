import { useMonths } from '../hooks/useDimensions';
import { useSubmissions } from '../hooks/useSubmissions';
import { StatusBadge } from '../components/ui/StatusBadge';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { useAuth } from '../hooks/useAuth';

export function SubmissionCalendarPage() {
  const { data: months, isLoading: loadingMonths } = useMonths();
  const { data: submissions, isLoading: loadingSubs } = useSubmissions({});
  const { user } = useAuth();

  if (loadingMonths || loadingSubs) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  const recentMonths = (months ?? [])
    .sort((a, b) => b.code.localeCompare(a.code))
    .slice(0, 12);

  const submissionsByMonth = new Map<string, typeof submissions extends { results: (infer T)[] } ? T[] : never>();
  for (const sub of submissions?.results ?? []) {
    const key = sub.reporting_month.code;
    if (!submissionsByMonth.has(key)) submissionsByMonth.set(key, []);
    submissionsByMonth.get(key)!.push(sub);
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Submission Calendar</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {recentMonths.map((month) => {
          const subs = submissionsByMonth.get(month.code) ?? [];
          return (
            <div key={month.id} className={`card ${month.is_locked ? 'opacity-60' : ''}`}>
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-semibold">{month.name}</h3>
                {month.is_locked && (
                  <span className="text-xs bg-gray-200 text-gray-600 px-2 py-0.5 rounded">Locked</span>
                )}
              </div>
              {month.submission_deadline && (
                <p className="text-xs text-gray-500 mb-2">
                  Deadline: {new Date(month.submission_deadline).toLocaleDateString()}
                </p>
              )}
              {subs.length > 0 ? (
                <div className="space-y-2">
                  {subs.map((s) => (
                    <div key={s.id} className="flex items-center justify-between text-sm">
                      <span>
                        {{ ml_enforcement: 'ML', str_statistics: 'STR', asset_recovery: 'Asset' }[s.fact_type]}
                      </span>
                      <StatusBadge status={s.status} />
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-gray-400">No submissions</p>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

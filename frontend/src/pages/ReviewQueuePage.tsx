import { useSubmissions } from '../hooks/useSubmissions';
import { SubmissionTable } from '../components/submissions/SubmissionTable';
import { useNavigate } from 'react-router-dom';
import type { Submission } from '../types/submission';

export function ReviewQueuePage() {
  const navigate = useNavigate();
  const { data: submitted, isLoading: loadingSub } = useSubmissions({ status: 'submitted' });
  const { data: underReview, isLoading: loadingRev } = useSubmissions({ status: 'under_review' });

  const allPending = [
    ...(submitted?.results ?? []),
    ...(underReview?.results ?? []),
  ].sort((a, b) => new Date(a.submitted_at ?? 0).getTime() - new Date(b.submitted_at ?? 0).getTime());

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Review Queue</h1>
      <p className="text-gray-500 text-sm mb-4">
        {allPending.length} submission(s) awaiting review
      </p>
      <div className="card">
        <table className="min-w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Agency</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Period</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Rows</th>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Submitted</th>
              <th className="px-4 py-3"></th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {allPending.map((s) => (
              <tr key={s.id} className="hover:bg-gray-50">
                <td className="px-4 py-3 font-medium">{s.agency.abbreviation}</td>
                <td className="px-4 py-3">{s.reporting_month.name}</td>
                <td className="px-4 py-3">
                  {{ ml_enforcement: 'ML Enforcement', str_statistics: 'STR Statistics', asset_recovery: 'Asset Recovery' }[s.fact_type]}
                </td>
                <td className="px-4 py-3">{s.row_count}</td>
                <td className="px-4 py-3 text-gray-500">{s.submitted_at ? new Date(s.submitted_at).toLocaleDateString() : '-'}</td>
                <td className="px-4 py-3">
                  <button
                    onClick={() => navigate(`/review/${s.id}`)}
                    className="text-primary-600 hover:text-primary-800 text-sm font-medium"
                  >
                    Review
                  </button>
                </td>
              </tr>
            ))}
            {allPending.length === 0 && (
              <tr><td colSpan={6} className="px-4 py-10 text-center text-gray-400">No submissions pending review</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

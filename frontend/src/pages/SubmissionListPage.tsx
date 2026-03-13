import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useSubmissions } from '../hooks/useSubmissions';
import { useAuth } from '../hooks/useAuth';
import { SubmissionTable } from '../components/submissions/SubmissionTable';

export function SubmissionListPage() {
  const navigate = useNavigate();
  const { canSubmit } = useAuth();
  const [statusFilter, setStatusFilter] = useState('');
  const [factTypeFilter, setFactTypeFilter] = useState('');

  const params: Record<string, string> = {};
  if (statusFilter) params.status = statusFilter;
  if (factTypeFilter) params.fact_type = factTypeFilter;

  const { data, isLoading } = useSubmissions(params);

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Submissions</h1>
        {canSubmit && (
          <button onClick={() => navigate('/submissions/new')} className="btn-primary">
            New Submission
          </button>
        )}
      </div>

      <div className="flex gap-3 mb-4">
        <select
          className="input-field w-auto"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All Statuses</option>
          <option value="draft">Draft</option>
          <option value="submitted">Submitted</option>
          <option value="under_review">Under Review</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
        </select>
        <select
          className="input-field w-auto"
          value={factTypeFilter}
          onChange={(e) => setFactTypeFilter(e.target.value)}
        >
          <option value="">All Data Types</option>
          <option value="ml_enforcement">ML Enforcement</option>
          <option value="str_statistics">STR Statistics</option>
          <option value="asset_recovery">Asset Recovery</option>
        </select>
      </div>

      <SubmissionTable
        submissions={data?.results ?? []}
        isLoading={isLoading}
      />
    </div>
  );
}

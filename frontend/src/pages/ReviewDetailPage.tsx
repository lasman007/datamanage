import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useSubmission, useApproveSubmission, useRejectSubmission, useStagingRows } from '../hooks/useSubmissions';
import { StatusBadge } from '../components/ui/StatusBadge';
import { SubmissionTimeline } from '../components/submissions/SubmissionTimeline';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { Modal } from '../components/ui/Modal';
import { factTypeLabels, formatNumber } from '../utils/formatters';

export function ReviewDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: submission, isLoading } = useSubmission(Number(id));
  const approveMutation = useApproveSubmission();
  const rejectMutation = useRejectSubmission();
  const { data: stagingRows } = useStagingRows(
    Number(id),
    submission?.fact_type ?? 'ml_enforcement'
  );
  const [showRejectModal, setShowRejectModal] = useState(false);
  const [rejectNotes, setRejectNotes] = useState('');

  if (isLoading || !submission) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  const handleApprove = () => {
    approveMutation.mutate(
      { id: submission.id, notes: 'Approved' },
      { onSuccess: () => navigate('/review') }
    );
  };

  const handleReject = () => {
    if (!rejectNotes.trim()) return;
    rejectMutation.mutate(
      { id: submission.id, notes: rejectNotes },
      { onSuccess: () => { setShowRejectModal(false); navigate('/review'); } }
    );
  };

  const rows = (stagingRows as Array<Record<string, unknown>>) || [];

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Review Submission</h1>
          <p className="text-gray-500">
            {submission.agency.name} - {factTypeLabels[submission.fact_type]} - {submission.reporting_month.name}
          </p>
        </div>
        <StatusBadge status={submission.status} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          {/* Data preview */}
          <div className="card">
            <h3 className="font-semibold mb-3">Data Preview ({rows.length} rows)</h3>
            <div className="overflow-x-auto max-h-96">
              {rows.length > 0 ? (
                <table className="min-w-full text-xs">
                  <thead className="bg-gray-50">
                    <tr>
                      {Object.keys(rows[0] ?? {})
                        .filter((k) => !['id', 'submission', 'validation_errors', 'created_at', 'updated_at'].includes(k))
                        .map((k) => (
                          <th key={k} className="px-2 py-1 text-left font-medium text-gray-500 uppercase whitespace-nowrap">
                            {k.replace(/_/g, ' ')}
                          </th>
                        ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y">
                    {rows.map((row, idx) => (
                      <tr key={idx} className="hover:bg-gray-50">
                        {Object.entries(row)
                          .filter(([k]) => !['id', 'submission', 'validation_errors', 'created_at', 'updated_at'].includes(k))
                          .map(([k, v]) => (
                            <td key={k} className="px-2 py-1 whitespace-nowrap">
                              {typeof v === 'number' ? formatNumber(v) : String(v ?? '')}
                            </td>
                          ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="text-gray-400 text-sm text-center py-6">No data rows</p>
              )}
            </div>
          </div>

          {/* Action buttons */}
          {['submitted', 'under_review'].includes(submission.status) && (
            <div className="card">
              <h3 className="font-semibold mb-3">Decision</h3>
              <div className="flex gap-3">
                <button
                  onClick={handleApprove}
                  className="btn-success"
                  disabled={approveMutation.isPending}
                >
                  {approveMutation.isPending ? 'Approving...' : 'Approve'}
                </button>
                <button
                  onClick={() => setShowRejectModal(true)}
                  className="btn-danger"
                >
                  Reject
                </button>
                <button className="btn-secondary" onClick={() => navigate('/review')}>
                  Back to Queue
                </button>
              </div>
            </div>
          )}
        </div>

        <div className="card h-fit">
          <h3 className="font-semibold mb-3">Timeline</h3>
          <SubmissionTimeline submission={submission} />
        </div>
      </div>

      <Modal isOpen={showRejectModal} onClose={() => setShowRejectModal(false)} title="Reject Submission">
        <div className="space-y-3">
          <p className="text-sm text-gray-600">Please provide a reason for rejection:</p>
          <textarea
            className="input-field h-24"
            value={rejectNotes}
            onChange={(e) => setRejectNotes(e.target.value)}
            placeholder="Explain what needs to be corrected..."
          />
          <div className="flex gap-3 justify-end">
            <button className="btn-secondary" onClick={() => setShowRejectModal(false)}>Cancel</button>
            <button
              className="btn-danger"
              onClick={handleReject}
              disabled={!rejectNotes.trim() || rejectMutation.isPending}
            >
              {rejectMutation.isPending ? 'Rejecting...' : 'Confirm Reject'}
            </button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

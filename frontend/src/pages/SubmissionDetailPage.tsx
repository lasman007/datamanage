import { useParams, useNavigate } from 'react-router-dom';
import { useSubmission, useSubmitSubmission, useValidateSubmission } from '../hooks/useSubmissions';
import { StatusBadge } from '../components/ui/StatusBadge';
import { SubmissionTimeline } from '../components/submissions/SubmissionTimeline';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { useAuth } from '../hooks/useAuth';
import { factTypeLabels, formatDate } from '../utils/formatters';
import { useState } from 'react';
import { ValidationErrors } from '../components/submissions/ValidationErrors';
import type { ValidationError } from '../types/submission';

export function SubmissionDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { canSubmit } = useAuth();
  const { data: submission, isLoading } = useSubmission(Number(id));
  const submitMutation = useSubmitSubmission();
  const validateMutation = useValidateSubmission();
  const [validationErrors, setValidationErrors] = useState<ValidationError[]>([]);

  if (isLoading || !submission) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  const handleValidate = () => {
    validateMutation.mutate(submission.id, {
      onSuccess: (data) => setValidationErrors(data.errors as ValidationError[]),
    });
  };

  const handleSubmit = () => {
    submitMutation.mutate(submission.id, {
      onSuccess: () => navigate('/submissions'),
      onError: (err: unknown) => {
        const errors = (err as { response?: { data?: { errors?: ValidationError[] } } })?.response?.data?.errors;
        if (errors) setValidationErrors(errors);
      },
    });
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">
            {submission.agency.abbreviation} - {factTypeLabels[submission.fact_type]}
          </h1>
          <p className="text-gray-500">{submission.reporting_month.name} | Version {submission.version}</p>
        </div>
        <StatusBadge status={submission.status} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <div className="card">
            <h3 className="font-semibold mb-3">Details</h3>
            <dl className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <dt className="text-gray-500">Agency</dt>
                <dd className="font-medium">{submission.agency.name}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Period</dt>
                <dd className="font-medium">{submission.reporting_month.name}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Data Source</dt>
                <dd className="font-medium capitalize">{submission.data_source.replace('_', ' ')}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Rows</dt>
                <dd className="font-medium">{submission.row_count}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Created</dt>
                <dd className="font-medium">{formatDate(submission.created_at)}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Validation</dt>
                <dd className={`font-medium ${submission.validation_passed ? 'text-green-600' : 'text-gray-400'}`}>
                  {submission.validation_passed ? 'Passed' : 'Not validated'}
                </dd>
              </div>
            </dl>
          </div>

          {validationErrors.length > 0 && (
            <ValidationErrors errors={validationErrors} />
          )}

          {submission.status === 'draft' && canSubmit && (
            <div className="card">
              <h3 className="font-semibold mb-3">Actions</h3>
              <div className="flex gap-3">
                <button onClick={() => navigate(`/submissions/${submission.id}/data-entry`)} className="btn-secondary">
                  Edit Data
                </button>
                <button onClick={() => navigate(`/submissions/${submission.id}/upload-csv`)} className="btn-secondary">
                  Upload CSV
                </button>
                <button onClick={handleValidate} className="btn-secondary" disabled={validateMutation.isPending}>
                  {validateMutation.isPending ? 'Validating...' : 'Validate'}
                </button>
                <button onClick={handleSubmit} className="btn-primary" disabled={submitMutation.isPending}>
                  {submitMutation.isPending ? 'Submitting...' : 'Submit for Review'}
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
    </div>
  );
}

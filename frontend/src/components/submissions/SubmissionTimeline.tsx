import type { Submission } from '../../types/submission';
import { formatDateTime } from '../../utils/formatters';

interface SubmissionTimelineProps {
  submission: Submission;
}

export function SubmissionTimeline({ submission }: SubmissionTimelineProps) {
  const steps = [
    {
      label: 'Created',
      date: submission.created_at,
      active: true,
    },
    {
      label: 'Submitted',
      date: submission.submitted_at,
      detail: submission.submitted_by
        ? `by ${submission.submitted_by.first_name} ${submission.submitted_by.last_name}`
        : undefined,
      active: ['submitted', 'under_review', 'approved', 'rejected'].includes(submission.status),
    },
    {
      label: submission.status === 'rejected' ? 'Rejected' : 'Approved',
      date: submission.reviewed_at,
      detail: submission.reviewed_by
        ? `by ${submission.reviewed_by.first_name} ${submission.reviewed_by.last_name}`
        : undefined,
      active: ['approved', 'rejected'].includes(submission.status),
    },
  ];

  return (
    <div className="space-y-4">
      {steps.map((step, i) => (
        <div key={i} className="flex items-start gap-3">
          <div className={`w-3 h-3 rounded-full mt-1.5 flex-shrink-0 ${
            step.active ? 'bg-primary-500' : 'bg-gray-300'
          }`} />
          <div>
            <p className={`text-sm font-medium ${step.active ? 'text-gray-900' : 'text-gray-400'}`}>
              {step.label}
            </p>
            {step.date && (
              <p className="text-xs text-gray-500">{formatDateTime(step.date)}</p>
            )}
            {step.detail && (
              <p className="text-xs text-gray-400">{step.detail}</p>
            )}
          </div>
        </div>
      ))}
      {submission.review_notes && (
        <div className="ml-6 p-3 bg-gray-50 rounded-lg">
          <p className="text-xs font-medium text-gray-500 mb-1">Review Notes</p>
          <p className="text-sm">{submission.review_notes}</p>
        </div>
      )}
    </div>
  );
}

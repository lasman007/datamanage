import { useParams, useNavigate } from 'react-router-dom';
import { useSubmission } from '../hooks/useSubmissions';
import { CSVUploader } from '../components/submissions/CSVUploader';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import { factTypeLabels } from '../utils/formatters';
import { submissionService } from '../services/submissionService';

export function CSVUploadPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: submission, isLoading } = useSubmission(Number(id));

  if (isLoading || !submission) {
    return <div className="flex justify-center py-20"><LoadingSpinner size="lg" /></div>;
  }

  const handleDownloadTemplate = async () => {
    const blob = await submissionService.downloadTemplate(submission.fact_type);
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${submission.fact_type}_template.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-2xl">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">CSV Upload</h1>
          <p className="text-gray-500">
            {submission.agency.abbreviation} - {factTypeLabels[submission.fact_type]} - {submission.reporting_month.name}
          </p>
        </div>
        <button className="btn-secondary" onClick={() => navigate(`/submissions/${submission.id}`)}>
          Back
        </button>
      </div>

      <div className="card mb-4">
        <h3 className="font-semibold mb-2">Step 1: Download Template</h3>
        <p className="text-sm text-gray-500 mb-3">
          Download the CSV template with the correct headers for {factTypeLabels[submission.fact_type]}.
        </p>
        <button onClick={handleDownloadTemplate} className="btn-secondary text-sm">
          Download Template
        </button>
      </div>

      <div className="card">
        <h3 className="font-semibold mb-2">Step 2: Upload Filled CSV</h3>
        <p className="text-sm text-gray-500 mb-3">
          Fill in the template and upload it. Existing staging data will be replaced.
        </p>
        <CSVUploader
          submissionId={submission.id}
          onSuccess={(rows) => {
            if (rows > 0) {
              setTimeout(() => navigate(`/submissions/${submission.id}/data-entry`), 1500);
            }
          }}
        />
      </div>
    </div>
  );
}

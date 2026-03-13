import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useCreateSubmission } from '../hooks/useSubmissions';
import { useMonths } from '../hooks/useDimensions';
import { submissionCreateSchema, type SubmissionCreateFormData } from '../utils/validators';
import { FormField } from '../components/ui/FormField';

export function SubmissionCreatePage() {
  const navigate = useNavigate();
  const createMutation = useCreateSubmission();
  const { data: months } = useMonths();

  const { register, handleSubmit, formState: { errors } } = useForm<SubmissionCreateFormData>({
    resolver: zodResolver(submissionCreateSchema),
  });

  const onSubmit = (data: SubmissionCreateFormData) => {
    createMutation.mutate(
      { reporting_month_id: data.reporting_month_id, fact_type: data.fact_type },
      {
        onSuccess: (sub) => navigate(`/submissions/${sub.id}/data-entry`),
      }
    );
  };

  const unlockedMonths = (months ?? []).filter((m) => !m.is_locked);

  return (
    <div className="max-w-lg">
      <h1 className="text-2xl font-bold mb-6">New Submission</h1>
      <div className="card">
        {createMutation.isError && (
          <div className="bg-danger-50 text-danger-600 p-3 rounded-lg mb-4 text-sm">
            {(createMutation.error as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
              'Failed to create submission.'}
          </div>
        )}
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <FormField label="Reporting Month" error={errors.reporting_month_id?.message} required>
            <select {...register('reporting_month_id', { valueAsNumber: true })} className="input-field">
              <option value="">Select month...</option>
              {unlockedMonths.map((m) => (
                <option key={m.id} value={m.id}>{m.name}</option>
              ))}
            </select>
          </FormField>

          <FormField label="Data Type" error={errors.fact_type?.message} required>
            <select {...register('fact_type')} className="input-field">
              <option value="">Select type...</option>
              <option value="ml_enforcement">ML Enforcement</option>
              <option value="str_statistics">STR Statistics</option>
              <option value="asset_recovery">Asset Recovery</option>
              <option value="supervisory_statistics">Supervisory Statistics</option>
            </select>
          </FormField>

          <div className="flex gap-3 pt-2">
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Creating...' : 'Create & Enter Data'}
            </button>
            <button type="button" className="btn-secondary" onClick={() => navigate('/submissions')}>
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

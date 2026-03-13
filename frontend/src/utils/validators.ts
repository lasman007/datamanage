import { z } from 'zod';

export const loginSchema = z.object({
  username: z.string().min(1, 'Username is required'),
  password: z.string().min(1, 'Password is required'),
});

export type LoginFormData = z.infer<typeof loginSchema>;

export const submissionCreateSchema = z.object({
  reporting_month_id: z.number({ required_error: 'Reporting month is required' }).positive(),
  fact_type: z.enum(['ml_enforcement', 'str_statistics', 'asset_recovery', 'supervisory_statistics'], {
    required_error: 'Fact type is required',
  }),
});

export type SubmissionCreateFormData = z.infer<typeof submissionCreateSchema>;

const nonNegativeInt = z.number().int().min(0, 'Must be 0 or greater');
const nonNegativeNum = z.number().min(0, 'Must be 0 or greater');

export const mlEnforcementRowSchema = z.object({
  sector_code: z.string().min(1, 'Sector is required'),
  predicate_offence_code: z.string().min(1, 'Predicate offence is required'),
  ml_classification_code: z.string().min(1, 'ML classification is required'),
  investigations_opened: nonNegativeInt,
  investigations_closed: nonNegativeInt,
  prosecutions_initiated: nonNegativeInt,
  prosecutions_completed: nonNegativeInt,
  convictions: nonNegativeInt,
  acquittals: nonNegativeInt,
  cases_pending: nonNegativeInt,
  sanctions_applied: nonNegativeInt,
  total_fines_ngn: nonNegativeNum,
});

export const strStatisticsRowSchema = z.object({
  sector_code: z.string().min(1, 'Sector is required'),
  risk_category_code: z.string().min(1, 'Risk category is required'),
  strs_received: nonNegativeInt,
  strs_analyzed: nonNegativeInt,
  strs_disseminated_lea: nonNegativeInt,
  strs_disseminated_fiu: nonNegativeInt,
  intelligence_reports_produced: nonNegativeInt,
  feedback_to_reporters: nonNegativeInt,
  average_analysis_days: nonNegativeNum,
});

export const assetRecoveryRowSchema = z.object({
  predicate_offence_code: z.string().min(1, 'Predicate offence is required'),
  asset_type_code: z.string().min(1, 'Asset type is required'),
  assets_frozen_count: nonNegativeInt,
  assets_frozen_value_ngn: nonNegativeNum,
  assets_seized_count: nonNegativeInt,
  assets_seized_value_ngn: nonNegativeNum,
  assets_confiscated_count: nonNegativeInt,
  assets_confiscated_value_ngn: nonNegativeNum,
  assets_returned_count: nonNegativeInt,
  assets_returned_value_ngn: nonNegativeNum,
});

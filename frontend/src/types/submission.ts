export type SubmissionStatus = 'draft' | 'submitted' | 'under_review' | 'approved' | 'rejected';
export type FactType = 'ml_enforcement' | 'str_statistics' | 'asset_recovery' | 'supervisory_statistics';
export type DataSource = 'manual' | 'csv_upload' | 'api';

export interface Submission {
  id: number;
  agency: { id: number; code: string; name: string; abbreviation: string };
  reporting_month: { id: number; code: string; name: string };
  fact_type: FactType;
  status: SubmissionStatus;
  version: number;
  data_source: DataSource;
  submitted_by: { id: number; username: string; first_name: string; last_name: string } | null;
  submitted_at: string | null;
  reviewed_by: { id: number; username: string; first_name: string; last_name: string } | null;
  reviewed_at: string | null;
  review_notes: string;
  row_count: number;
  validation_passed: boolean;
  created_at: string;
  updated_at: string;
}

export interface ValidationError {
  row: number | null;
  field: string;
  code: string;
  message: string;
  severity: 'error' | 'warning';
}

export interface StagingMLEnforcement {
  id: number;
  submission: number;
  sector_code: string;
  predicate_offence_code: string;
  ml_classification_code: string;
  investigations_opened: number;
  investigations_closed: number;
  prosecutions_initiated: number;
  prosecutions_completed: number;
  convictions: number;
  acquittals: number;
  cases_pending: number;
  sanctions_applied: number;
  total_fines_ngn: number;
  validation_errors: ValidationError[];
}

export interface StagingSTRStatistics {
  id: number;
  submission: number;
  sector_code: string;
  risk_category_code: string;
  strs_received: number;
  strs_analyzed: number;
  strs_disseminated_lea: number;
  strs_disseminated_fiu: number;
  intelligence_reports_produced: number;
  feedback_to_reporters: number;
  average_analysis_days: number;
  validation_errors: ValidationError[];
}

export interface StagingAssetRecovery {
  id: number;
  submission: number;
  predicate_offence_code: string;
  asset_type_code: string;
  assets_frozen_count: number;
  assets_frozen_value_ngn: number;
  assets_seized_count: number;
  assets_seized_value_ngn: number;
  assets_confiscated_count: number;
  assets_confiscated_value_ngn: number;
  assets_returned_count: number;
  assets_returned_value_ngn: number;
  validation_errors: ValidationError[];
}

export type StagingRow = StagingMLEnforcement | StagingSTRStatistics | StagingAssetRecovery;

export interface SubmissionCreatePayload {
  reporting_month_id: number;
  fact_type: FactType;
  data_source?: DataSource;
}

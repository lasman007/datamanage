export interface DashboardSummary {
  total_submissions: number;
  approved_submissions: number;
  pending_submissions: number;
  rejected_submissions: number;
  agencies_reporting: number;
  total_agencies: number;
  compliance_rate: number;
  current_period: string;
}

export interface TrendDataPoint {
  month: string;
  value: number;
  label?: string;
}

export interface AgencyComplianceItem {
  agency_code: string;
  agency_name: string;
  submitted: number;
  approved: number;
  rejected: number;
  pending: number;
  compliance_rate: number;
}

export interface NationalSummary {
  total_investigations: number;
  total_prosecutions: number;
  total_convictions: number;
  total_strs_received: number;
  total_strs_disseminated: number;
  total_assets_frozen_value: number;
  total_assets_recovered_value: number;
  period_start: string;
  period_end: string;
}

export interface AuditLogEntry {
  id: number;
  timestamp: string;
  user: string;
  agency: string;
  action: string;
  resource_type: string;
  resource_id: string;
  details: Record<string, unknown>;
  ip_address: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

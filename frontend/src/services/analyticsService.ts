import api from './api';
import type {
  DashboardSummary,
  TrendDataPoint,
  AgencyComplianceItem,
  NationalSummary,
  AuditLogEntry,
  PaginatedResponse,
} from '../types/analytics';

export const analyticsService = {
  getDashboardSummary: async (): Promise<DashboardSummary> => {
    const { data } = await api.get('/analytics/dashboard/');
    return data;
  },

  getMonthlyTrends: async (factType: string, metric: string, months?: number): Promise<TrendDataPoint[]> => {
    const { data } = await api.get('/analytics/trends/', {
      params: { fact_type: factType, metric, months: months ?? 12 },
    });
    return data;
  },

  getAgencyCompliance: async (): Promise<AgencyComplianceItem[]> => {
    const { data } = await api.get('/analytics/compliance/');
    return data;
  },

  getNationalSummary: async (periodStart?: string, periodEnd?: string): Promise<NationalSummary> => {
    const { data } = await api.get('/analytics/national-summary/', {
      params: { period_start: periodStart, period_end: periodEnd },
    });
    return data;
  },

  getAuditLog: async (params?: Record<string, string>): Promise<PaginatedResponse<AuditLogEntry>> => {
    const { data } = await api.get('/audit/', { params });
    return data;
  },
};

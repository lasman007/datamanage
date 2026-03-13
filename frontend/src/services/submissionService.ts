import api from './api';
import type { PaginatedResponse } from '../types/analytics';
import type {
  Submission,
  SubmissionCreatePayload,
  FactType,
  StagingMLEnforcement,
  StagingSTRStatistics,
  StagingAssetRecovery,
} from '../types/submission';

export const submissionService = {
  list: async (params?: Record<string, string>): Promise<PaginatedResponse<Submission>> => {
    const { data } = await api.get('/submissions/', { params });
    return data;
  },

  get: async (id: number): Promise<Submission> => {
    const { data } = await api.get(`/submissions/${id}/`);
    return data;
  },

  create: async (payload: SubmissionCreatePayload): Promise<Submission> => {
    const { data } = await api.post('/submissions/', payload);
    return data;
  },

  submit: async (id: number): Promise<Submission> => {
    const { data } = await api.post(`/submissions/${id}/submit/`);
    return data;
  },

  approve: async (id: number, notes?: string): Promise<Submission> => {
    const { data } = await api.post(`/submissions/${id}/approve/`, { review_notes: notes });
    return data;
  },

  reject: async (id: number, notes: string): Promise<Submission> => {
    const { data } = await api.post(`/submissions/${id}/reject/`, { review_notes: notes });
    return data;
  },

  validate: async (id: number): Promise<{ valid: boolean; errors: unknown[] }> => {
    const { data } = await api.post(`/submissions/${id}/validate/`);
    return data;
  },

  // Staging rows
  getStagingRows: async (submissionId: number, factType: FactType) => {
    const { data } = await api.get(`/submissions/${submissionId}/staging/`);
    return data;
  },

  addStagingRow: async (submissionId: number, row: Record<string, unknown>) => {
    const { data } = await api.post(`/submissions/${submissionId}/staging/`, row);
    return data;
  },

  updateStagingRow: async (submissionId: number, rowId: number, row: Record<string, unknown>) => {
    const { data } = await api.put(`/submissions/${submissionId}/staging/${rowId}/`, row);
    return data;
  },

  deleteStagingRow: async (submissionId: number, rowId: number) => {
    await api.delete(`/submissions/${submissionId}/staging/${rowId}/`);
  },

  // CSV
  downloadTemplate: async (factType: FactType): Promise<Blob> => {
    const { data } = await api.get(`/submissions/csv-template/${factType}/`, {
      responseType: 'blob',
    });
    return data;
  },

  uploadCSV: async (submissionId: number, file: File): Promise<{ rows_parsed: number; errors: unknown[] }> => {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post(`/submissions/${submissionId}/upload-csv/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },
};

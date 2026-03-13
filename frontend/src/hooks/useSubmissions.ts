import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { submissionService } from '../services/submissionService';
import type { SubmissionCreatePayload, FactType } from '../types/submission';

export function useSubmissions(params?: Record<string, string>) {
  return useQuery({
    queryKey: ['submissions', params],
    queryFn: () => submissionService.list(params),
  });
}

export function useSubmission(id: number) {
  return useQuery({
    queryKey: ['submission', id],
    queryFn: () => submissionService.get(id),
    enabled: id > 0,
  });
}

export function useCreateSubmission() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: SubmissionCreatePayload) => submissionService.create(payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['submissions'] }),
  });
}

export function useSubmitSubmission() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: number) => submissionService.submit(id),
    onSuccess: (_, id) => {
      queryClient.invalidateQueries({ queryKey: ['submissions'] });
      queryClient.invalidateQueries({ queryKey: ['submission', id] });
    },
  });
}

export function useApproveSubmission() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, notes }: { id: number; notes?: string }) =>
      submissionService.approve(id, notes),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['submissions'] });
      queryClient.invalidateQueries({ queryKey: ['submission', id] });
    },
  });
}

export function useRejectSubmission() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, notes }: { id: number; notes: string }) =>
      submissionService.reject(id, notes),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['submissions'] });
      queryClient.invalidateQueries({ queryKey: ['submission', id] });
    },
  });
}

export function useValidateSubmission() {
  return useMutation({
    mutationFn: (id: number) => submissionService.validate(id),
  });
}

export function useStagingRows(submissionId: number, factType: FactType) {
  return useQuery({
    queryKey: ['staging', submissionId, factType],
    queryFn: () => submissionService.getStagingRows(submissionId, factType),
    enabled: submissionId > 0,
  });
}

export function useUploadCSV() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ submissionId, file }: { submissionId: number; file: File }) =>
      submissionService.uploadCSV(submissionId, file),
    onSuccess: (_, { submissionId }) => {
      queryClient.invalidateQueries({ queryKey: ['staging', submissionId] });
    },
  });
}

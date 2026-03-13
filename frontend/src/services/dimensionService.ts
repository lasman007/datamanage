import api from './api';
import type {
  DimMonth, DimAgency, DimSector, DimPredicateOffence,
  DimMLClassification, DimSanctionType, DimAssetType, DimRiskCategory,
  DimInfractionCategory,
} from '../types/dimension';

function createDimensionService<T>(endpoint: string) {
  return {
    list: async (params?: Record<string, string>): Promise<T[]> => {
      const { data } = await api.get(`/dimensions/${endpoint}/`, { params: { ...params, page_size: 200 } });
      return data.results ?? data;
    },
    get: async (id: number): Promise<T> => {
      const { data } = await api.get(`/dimensions/${endpoint}/${id}/`);
      return data;
    },
    create: async (payload: Partial<T>): Promise<T> => {
      const { data } = await api.post(`/dimensions/${endpoint}/`, payload);
      return data;
    },
    update: async (id: number, payload: Partial<T>): Promise<T> => {
      const { data } = await api.put(`/dimensions/${endpoint}/${id}/`, payload);
      return data;
    },
    delete: async (id: number): Promise<void> => {
      await api.delete(`/dimensions/${endpoint}/${id}/`);
    },
  };
}

export const monthService = createDimensionService<DimMonth>('months');
export const agencyService = createDimensionService<DimAgency>('agencies');
export const sectorService = createDimensionService<DimSector>('sectors');
export const predicateOffenceService = createDimensionService<DimPredicateOffence>('predicate-offences');
export const mlClassificationService = createDimensionService<DimMLClassification>('ml-classifications');
export const sanctionTypeService = createDimensionService<DimSanctionType>('sanction-types');
export const assetTypeService = createDimensionService<DimAssetType>('asset-types');
export const riskCategoryService = createDimensionService<DimRiskCategory>('risk-categories');
export const infractionCategoryService = createDimensionService<DimInfractionCategory>('infraction-categories');

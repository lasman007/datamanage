import { useQuery } from '@tanstack/react-query';
import {
  monthService, agencyService, sectorService, predicateOffenceService,
  mlClassificationService, sanctionTypeService, assetTypeService,
  riskCategoryService, infractionCategoryService,
} from '../services/dimensionService';

export function useMonths() {
  return useQuery({ queryKey: ['dimensions', 'months'], queryFn: () => monthService.list() });
}

export function useAgencies() {
  return useQuery({ queryKey: ['dimensions', 'agencies'], queryFn: () => agencyService.list() });
}

export function useSectors() {
  return useQuery({ queryKey: ['dimensions', 'sectors'], queryFn: () => sectorService.list() });
}

export function usePredicateOffences() {
  return useQuery({ queryKey: ['dimensions', 'predicate-offences'], queryFn: () => predicateOffenceService.list() });
}

export function useMLClassifications() {
  return useQuery({ queryKey: ['dimensions', 'ml-classifications'], queryFn: () => mlClassificationService.list() });
}

export function useSanctionTypes() {
  return useQuery({ queryKey: ['dimensions', 'sanction-types'], queryFn: () => sanctionTypeService.list() });
}

export function useAssetTypes() {
  return useQuery({ queryKey: ['dimensions', 'asset-types'], queryFn: () => assetTypeService.list() });
}

export function useRiskCategories() {
  return useQuery({ queryKey: ['dimensions', 'risk-categories'], queryFn: () => riskCategoryService.list() });
}

export function useInfractionCategories() {
  return useQuery({ queryKey: ['dimensions', 'infraction-categories'], queryFn: () => infractionCategoryService.list() });
}

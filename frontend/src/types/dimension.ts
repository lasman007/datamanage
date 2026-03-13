export interface DimBase {
  id: number;
  code: string;
  name: string;
  is_active: boolean;
  sort_order: number;
}

export interface DimMonth extends DimBase {
  year: number;
  month: number;
  quarter: number;
  is_locked: boolean;
  submission_deadline: string | null;
}

export interface DimAgency extends DimBase {
  abbreviation: string;
  agency_type: 'LEA' | 'FIU' | 'REGULATOR' | 'CUSTOMS' | 'MOJ' | 'OTHER';
  parent_ministry: string;
  contact_email: string;
}

export interface DimSector extends DimBase {
  description: string;
}

export interface DimPredicateOffence extends DimBase {
  fatf_category: string;
  description: string;
}

export interface DimMLClassification extends DimBase {
  description: string;
}

export interface DimSanctionType extends DimBase {
  description: string;
}

export interface DimAssetType extends DimBase {
  description: string;
}

export interface DimRiskCategory extends DimBase {
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'VERY_HIGH';
  description: string;
}

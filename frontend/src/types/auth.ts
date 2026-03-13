export type UserRole = 'national_admin' | 'agency_admin' | 'agency_analyst' | 'viewer';

export interface Agency {
  id: number;
  code: string;
  name: string;
  abbreviation: string;
  agency_type: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
  agency: Agency | null;
  phone: string;
  designation: string;
  is_active: boolean;
}

export interface TokenResponse {
  access: string;
  refresh: string;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

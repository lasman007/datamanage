import { useAuthStore } from '../store/authStore';
import type { UserRole } from '../types/auth';

export function useAuth() {
  const { user, isAuthenticated, isLoading, error, login, logout, loadUser, clearError } =
    useAuthStore();

  const hasRole = (...roles: UserRole[]) => !!user && roles.includes(user.role);
  const isNationalAdmin = hasRole('national_admin');
  const isAgencyAdmin = hasRole('agency_admin', 'national_admin');
  const canSubmit = hasRole('agency_analyst', 'agency_admin', 'national_admin');
  const canApprove = hasRole('national_admin');

  return {
    user,
    isAuthenticated,
    isLoading,
    error,
    login,
    logout,
    loadUser,
    clearError,
    hasRole,
    isNationalAdmin,
    isAgencyAdmin,
    canSubmit,
    canApprove,
  };
}

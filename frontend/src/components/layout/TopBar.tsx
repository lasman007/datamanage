import { useAuth } from '../../hooks/useAuth';

const roleBadgeColors: Record<string, string> = {
  national_admin: 'bg-purple-100 text-purple-700',
  agency_admin: 'bg-blue-100 text-blue-700',
  agency_analyst: 'bg-green-100 text-green-700',
  viewer: 'bg-gray-100 text-gray-700',
};

const roleLabels: Record<string, string> = {
  national_admin: 'National Admin',
  agency_admin: 'Agency Admin',
  agency_analyst: 'Analyst',
  viewer: 'Viewer',
};

export function TopBar() {
  const { user, logout } = useAuth();

  return (
    <header className="fixed left-0 right-0 top-0 z-30 flex h-16 items-center justify-between border-b border-gray-200 bg-white pl-64 pr-6">
      {/* Left: Breadcrumb / Title */}
      <div className="flex items-center">
        <h1 className="text-lg font-semibold text-gray-800">
          AML/CFT Statistical Data Portal
        </h1>
      </div>

      {/* Right: User info + Logout */}
      <div className="flex items-center gap-3">
        {user && (
          <>
            <span className="text-sm font-medium text-gray-700">
              {user.first_name}
            </span>
            <span
              className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
                roleBadgeColors[user.role] ?? 'bg-gray-100 text-gray-700'
              }`}
            >
              {roleLabels[user.role] ?? user.role}
            </span>
            {user.agency && (
              <span className="inline-flex items-center rounded-full bg-gray-100 px-2.5 py-0.5 text-xs font-medium text-gray-600">
                {user.agency.abbreviation}
              </span>
            )}
          </>
        )}
        <button
          onClick={logout}
          className="ml-2 rounded-lg border border-gray-300 px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Logout
        </button>
      </div>
    </header>
  );
}

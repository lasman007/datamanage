import { NavLink, useLocation } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';

interface NavItem {
  label: string;
  path: string;
  icon: string;
  adminOnly?: boolean;
  approverOnly?: boolean;
  reportOnly?: boolean;
}

const navItems: NavItem[] = [
  { label: 'Dashboard', path: '/', icon: '⌂' },
  { label: 'Submissions', path: '/submissions', icon: '✉' },
  { label: 'Review Queue', path: '/review', icon: '✔', approverOnly: true },
  { label: 'Analytics', path: '/analytics', icon: '≡' },
  { label: 'Trends', path: '/trends', icon: '↗' },
  { label: 'Reports', path: '/reports', icon: '⬇', reportOnly: true },
  { label: 'Calendar', path: '/calendar', icon: '✷' },
  { label: 'Dimensions', path: '/dimensions', icon: '☰', adminOnly: true },
  { label: 'Users', path: '/users', icon: '☺', adminOnly: true },
  { label: 'Audit Log', path: '/audit', icon: '⚑', adminOnly: true },
];

export function Sidebar() {
  const { isNationalAdmin, canApprove, user } = useAuth();
  const location = useLocation();

  const canAccessReports =
    isNationalAdmin || user?.role === 'agency_admin';

  const visibleItems = navItems.filter((item) => {
    if (item.adminOnly && !isNationalAdmin) return false;
    if (item.approverOnly && !canApprove) return false;
    if (item.reportOnly && !canAccessReports) return false;
    return true;
  });

  const isActive = (path: string) => {
    if (path === '/') return location.pathname === '/';
    return location.pathname.startsWith(path);
  };

  return (
    <aside className="fixed left-0 top-0 z-40 flex h-screen w-64 flex-col bg-primary-900 text-white">
      {/* Logo */}
      <div className="flex h-16 items-center border-b border-primary-700 px-6">
        <div>
          <span className="text-xl font-bold tracking-wide">NFIU</span>
          <span className="ml-2 text-sm font-medium text-primary-300">AML/CFT Portal</span>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {visibleItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/'}
            className={`flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition-colors ${
              isActive(item.path)
                ? 'bg-primary-700 text-white'
                : 'text-primary-200 hover:bg-primary-800 hover:text-white'
            }`}
          >
            <span className="text-lg leading-none">{item.icon}</span>
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}

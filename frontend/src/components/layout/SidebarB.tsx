import { NavLink, useLocation } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';

interface NavItem {
  label: string;
  path: string;
  icon: string;
  adminOnly?: boolean;
  approverOnly?: boolean;
}

const navItems: NavItem[] = [
  { label: 'Dashboard', path: '/', icon: '\u2302' },
  { label: 'Submissions', path: '/submissions', icon: '\u2709' },
  { label: 'Review Queue', path: '/review', icon: '\u2714', approverOnly: true },
  { label: 'Analytics', path: '/analytics', icon: '\u2261' },
  { label: 'Trends', path: '/trends', icon: '\u2197' },
  { label: 'Calendar', path: '/calendar', icon: '\u2637' },
  { label: 'Dimensions', path: '/dimensions', icon: '\u2630', adminOnly: true },
  { label: 'Users', path: '/users', icon: '\u263A', adminOnly: true },
  { label: 'Audit Log', path: '/audit', icon: '\u2691', adminOnly: true },
];

export function Sidebar() {
  const { isNationalAdmin, canApprove } = useAuth();
  const location = useLocation();

  const visibleItems = navItems.filter((item) => {
    if (item.adminOnly && !isNationalAdmin) return false;
    if (item.approverOnly && !canApprove) return false;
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

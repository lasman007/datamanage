import { useQuery } from '@tanstack/react-query';
import api from '../services/api';
import { DataTable, type Column } from '../components/ui/DataTable';
import type { User } from '../types/auth';

export function UserManagementPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['users'],
    queryFn: async () => {
      const { data } = await api.get('/auth/users/');
      return data.results ?? data;
    },
  });

  const columns: Column<User>[] = [
    { key: 'username', header: 'Username' },
    {
      key: 'name',
      header: 'Name',
      render: (row) => `${row.first_name} ${row.last_name}`.trim() || '-',
    },
    { key: 'email', header: 'Email' },
    {
      key: 'role',
      header: 'Role',
      render: (row) => (
        <span className="text-xs font-medium px-2 py-0.5 rounded bg-gray-100">
          {row.role.replace('_', ' ')}
        </span>
      ),
    },
    {
      key: 'agency',
      header: 'Agency',
      render: (row) => row.agency?.abbreviation ?? '-',
    },
    {
      key: 'is_active',
      header: 'Active',
      render: (row) => (
        <span className={row.is_active ? 'text-green-600' : 'text-red-500'}>
          {row.is_active ? 'Yes' : 'No'}
        </span>
      ),
    },
  ];

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">User Management</h1>
      </div>
      <div className="card">
        <DataTable
          columns={columns}
          data={(data as User[]) ?? []}
          isLoading={isLoading}
          emptyMessage="No users found"
        />
      </div>
    </div>
  );
}

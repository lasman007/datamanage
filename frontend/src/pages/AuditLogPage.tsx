import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { analyticsService } from '../services/analyticsService';
import { DataTable, type Column } from '../components/ui/DataTable';
import { formatDateTime } from '../utils/formatters';
import type { AuditLogEntry } from '../types/analytics';

export function AuditLogPage() {
  const [actionFilter, setActionFilter] = useState('');
  const params: Record<string, string> = {};
  if (actionFilter) params.action = actionFilter;

  const { data, isLoading } = useQuery({
    queryKey: ['audit-log', params],
    queryFn: () => analyticsService.getAuditLog(params),
  });

  const columns: Column<AuditLogEntry>[] = [
    {
      key: 'timestamp',
      header: 'Timestamp',
      render: (row) => formatDateTime(row.timestamp),
    },
    { key: 'user', header: 'User' },
    { key: 'agency', header: 'Agency' },
    {
      key: 'action',
      header: 'Action',
      render: (row) => (
        <span className={`text-xs font-medium px-2 py-0.5 rounded ${
          {
            APPROVE: 'bg-green-100 text-green-700',
            REJECT: 'bg-red-100 text-red-700',
            SUBMIT: 'bg-blue-100 text-blue-700',
            CREATE: 'bg-gray-100 text-gray-700',
            UPDATE: 'bg-yellow-100 text-yellow-700',
            LOGIN: 'bg-purple-100 text-purple-700',
          }[row.action] ?? 'bg-gray-100 text-gray-700'
        }`}>
          {row.action}
        </span>
      ),
    },
    { key: 'resource_type', header: 'Resource' },
    { key: 'resource_id', header: 'ID' },
  ];

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Audit Log</h1>

      <div className="flex gap-3 mb-4">
        <select className="input-field w-auto" value={actionFilter} onChange={(e) => setActionFilter(e.target.value)}>
          <option value="">All Actions</option>
          <option value="CREATE">Create</option>
          <option value="UPDATE">Update</option>
          <option value="SUBMIT">Submit</option>
          <option value="APPROVE">Approve</option>
          <option value="REJECT">Reject</option>
          <option value="LOGIN">Login</option>
          <option value="UPLOAD">Upload</option>
        </select>
      </div>

      <div className="card">
        <DataTable
          columns={columns}
          data={data?.results ?? []}
          isLoading={isLoading}
          emptyMessage="No audit log entries found"
        />
      </div>
    </div>
  );
}

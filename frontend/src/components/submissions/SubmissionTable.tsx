import { useNavigate } from 'react-router-dom';
import type { Submission } from '../../types/submission';
import { StatusBadge } from '../ui/StatusBadge';
import { DataTable, type Column } from '../ui/DataTable';
import { formatDate, factTypeLabels } from '../../utils/formatters';

interface SubmissionTableProps {
  submissions: Submission[];
  isLoading?: boolean;
}

export function SubmissionTable({ submissions, isLoading }: SubmissionTableProps) {
  const navigate = useNavigate();

  const columns: Column<Submission>[] = [
    {
      key: 'agency',
      header: 'Agency',
      render: (row) => row.agency.abbreviation,
    },
    {
      key: 'reporting_month',
      header: 'Period',
      render: (row) => row.reporting_month.name,
    },
    {
      key: 'fact_type',
      header: 'Data Type',
      render: (row) => factTypeLabels[row.fact_type] || row.fact_type,
    },
    {
      key: 'status',
      header: 'Status',
      render: (row) => <StatusBadge status={row.status} />,
    },
    {
      key: 'version',
      header: 'Ver',
      render: (row) => `v${row.version}`,
    },
    {
      key: 'row_count',
      header: 'Rows',
    },
    {
      key: 'created_at',
      header: 'Created',
      render: (row) => formatDate(row.created_at),
    },
  ];

  return (
    <DataTable
      columns={columns}
      data={submissions}
      onRowClick={(row) => navigate(`/submissions/${row.id}`)}
      isLoading={isLoading}
      emptyMessage="No submissions found"
    />
  );
}

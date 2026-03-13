import { useState } from 'react';
import { useAgencies, useSectors, usePredicateOffences, useMonths } from '../hooks/useDimensions';
import { DataTable, type Column } from '../components/ui/DataTable';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import type { DimBase } from '../types/dimension';

type DimTab = 'months' | 'agencies' | 'sectors' | 'offences';

export function DimensionManagementPage() {
  const [tab, setTab] = useState<DimTab>('agencies');
  const { data: agencies, isLoading: loadingAgencies } = useAgencies();
  const { data: sectors, isLoading: loadingSectors } = useSectors();
  const { data: offences, isLoading: loadingOffences } = usePredicateOffences();
  const { data: months, isLoading: loadingMonths } = useMonths();

  const tabs: Array<{ key: DimTab; label: string }> = [
    { key: 'agencies', label: 'Agencies' },
    { key: 'sectors', label: 'Sectors' },
    { key: 'offences', label: 'Predicate Offences' },
    { key: 'months', label: 'Reporting Months' },
  ];

  const baseColumns: Column<DimBase & { id: number }>[] = [
    { key: 'code', header: 'Code' },
    { key: 'name', header: 'Name' },
    {
      key: 'is_active',
      header: 'Active',
      render: (row) => (
        <span className={`text-xs font-medium ${row.is_active ? 'text-green-600' : 'text-gray-400'}`}>
          {row.is_active ? 'Yes' : 'No'}
        </span>
      ),
    },
    { key: 'sort_order', header: 'Order' },
  ];

  const getTabContent = () => {
    switch (tab) {
      case 'agencies':
        return {
          data: (agencies ?? []) as Array<DimBase & { id: number }>,
          isLoading: loadingAgencies,
          columns: baseColumns,
        };
      case 'sectors':
        return {
          data: (sectors ?? []) as Array<DimBase & { id: number }>,
          isLoading: loadingSectors,
          columns: baseColumns,
        };
      case 'offences':
        return {
          data: (offences ?? []) as Array<DimBase & { id: number }>,
          isLoading: loadingOffences,
          columns: baseColumns,
        };
      case 'months':
        return {
          data: (months ?? []) as Array<DimBase & { id: number }>,
          isLoading: loadingMonths,
          columns: baseColumns,
        };
    }
  };

  const content = getTabContent();

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Dimension Management</h1>

      <div className="flex gap-1 mb-6 border-b">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
              tab === t.key
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className="card">
        <DataTable
          columns={content.columns}
          data={content.data}
          isLoading={content.isLoading}
          emptyMessage="No dimension records found"
        />
      </div>
    </div>
  );
}

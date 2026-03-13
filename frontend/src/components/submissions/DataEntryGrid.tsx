import { useState } from 'react';
import { useStagingRows } from '../../hooks/useSubmissions';
import { submissionService } from '../../services/submissionService';
import { useQueryClient } from '@tanstack/react-query';
import { LoadingSpinner } from '../ui/LoadingSpinner';
import type { FactType } from '../../types/submission';

interface FieldDef {
  key: string;
  label: string;
  type: 'text' | 'number' | 'select';
  options?: Array<{ code: string; name: string }>;
}

interface DataEntryGridProps {
  submissionId: number;
  factType: FactType;
  fields: FieldDef[];
  readOnly?: boolean;
}

export function DataEntryGrid({ submissionId, factType, fields, readOnly }: DataEntryGridProps) {
  const { data: rows, isLoading } = useStagingRows(submissionId, factType);
  const queryClient = useQueryClient();
  const [editingRow, setEditingRow] = useState<Record<string, unknown> | null>(null);
  const [saving, setSaving] = useState(false);

  const emptyRow = (): Record<string, unknown> =>
    Object.fromEntries(fields.map((f) => [f.key, f.type === 'number' ? 0 : '']));

  const handleAddRow = () => {
    setEditingRow(emptyRow());
  };

  const handleSaveRow = async () => {
    if (!editingRow) return;
    setSaving(true);
    try {
      await submissionService.addStagingRow(submissionId, editingRow);
      queryClient.invalidateQueries({ queryKey: ['staging', submissionId] });
      setEditingRow(null);
    } catch (err) {
      console.error('Failed to save row', err);
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteRow = async (rowId: number) => {
    try {
      await submissionService.deleteStagingRow(submissionId, rowId);
      queryClient.invalidateQueries({ queryKey: ['staging', submissionId] });
    } catch (err) {
      console.error('Failed to delete row', err);
    }
  };

  if (isLoading) return <div className="flex justify-center py-8"><LoadingSpinner /></div>;

  const dataRows = (rows as Array<Record<string, unknown>>) || [];

  return (
    <div>
      <div className="overflow-x-auto border rounded-lg">
        <table className="min-w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">#</th>
              {fields.map((f) => (
                <th key={f.key} className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">
                  {f.label}
                </th>
              ))}
              {!readOnly && <th className="px-3 py-2 w-20"></th>}
            </tr>
          </thead>
          <tbody className="divide-y">
            {dataRows.map((row, idx) => (
              <tr key={row.id as number} className="hover:bg-gray-50">
                <td className="px-3 py-2 text-gray-400">{idx + 1}</td>
                {fields.map((f) => (
                  <td key={f.key} className="px-3 py-2">
                    {f.options
                      ? f.options.find((o) => o.code === row[f.key])?.name || row[f.key]
                      : String(row[f.key] ?? '')}
                  </td>
                ))}
                {!readOnly && (
                  <td className="px-3 py-2">
                    <button
                      onClick={() => handleDeleteRow(row.id as number)}
                      className="text-red-500 hover:text-red-700 text-xs"
                    >
                      Delete
                    </button>
                  </td>
                )}
              </tr>
            ))}
            {/* Editing row */}
            {editingRow && (
              <tr className="bg-blue-50">
                <td className="px-3 py-2 text-gray-400">*</td>
                {fields.map((f) => (
                  <td key={f.key} className="px-3 py-1">
                    {f.type === 'select' && f.options ? (
                      <select
                        className="input-field text-sm py-1"
                        value={(editingRow[f.key] as string) || ''}
                        onChange={(e) => setEditingRow({ ...editingRow, [f.key]: e.target.value })}
                      >
                        <option value="">Select...</option>
                        {f.options.map((o) => (
                          <option key={o.code} value={o.code}>{o.name}</option>
                        ))}
                      </select>
                    ) : (
                      <input
                        type={f.type}
                        className="input-field text-sm py-1"
                        value={String(editingRow[f.key] ?? '')}
                        onChange={(e) =>
                          setEditingRow({
                            ...editingRow,
                            [f.key]: f.type === 'number' ? Number(e.target.value) : e.target.value,
                          })
                        }
                      />
                    )}
                  </td>
                ))}
                <td className="px-3 py-2 space-x-1">
                  <button onClick={handleSaveRow} disabled={saving} className="text-primary-600 hover:text-primary-800 text-xs font-medium">
                    {saving ? '...' : 'Save'}
                  </button>
                  <button onClick={() => setEditingRow(null)} className="text-gray-400 hover:text-gray-600 text-xs">
                    Cancel
                  </button>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
      {!readOnly && !editingRow && (
        <button onClick={handleAddRow} className="btn-secondary mt-3 text-sm">
          + Add Row
        </button>
      )}
      {dataRows.length === 0 && !editingRow && (
        <p className="text-center text-gray-400 text-sm py-6">No data rows yet. Add a row or upload a CSV.</p>
      )}
    </div>
  );
}

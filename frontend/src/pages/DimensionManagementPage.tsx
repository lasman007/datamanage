import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  monthService, agencyService, sectorService, predicateOffenceService,
  mlClassificationService, sanctionTypeService, assetTypeService, riskCategoryService,
} from '../services/dimensionService';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { FormField } from '../components/ui/FormField';
import type {
  DimBase, DimMonth, DimAgency, DimSector, DimPredicateOffence,
  DimMLClassification, DimSanctionType, DimAssetType, DimRiskCategory,
} from '../types/dimension';

// ── Tab config ───────────────────────────────────────────────────

type DimTab = 'months' | 'agencies' | 'sectors' | 'offences' | 'ml_classifications' | 'sanction_types' | 'asset_types' | 'risk_categories';

const TABS: Array<{ key: DimTab; label: string }> = [
  { key: 'agencies', label: 'Agencies' },
  { key: 'months', label: 'Reporting Months' },
  { key: 'sectors', label: 'Sectors' },
  { key: 'offences', label: 'Predicate Offences' },
  { key: 'ml_classifications', label: 'ML Classifications' },
  { key: 'sanction_types', label: 'Sanction Types' },
  { key: 'asset_types', label: 'Asset Types' },
  { key: 'risk_categories', label: 'Risk Categories' },
];

const AGENCY_TYPES = ['LEA', 'FIU', 'REGULATOR', 'CUSTOMS', 'MOJ', 'OTHER'];
const RISK_LEVELS = ['LOW', 'MEDIUM', 'HIGH', 'VERY_HIGH'];

// ── Helpers ──────────────────────────────────────────────────────

function ActiveBadge({ active }: { active: boolean }) {
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-400'}`}>
      {active ? 'Active' : 'Inactive'}
    </span>
  );
}

// ── Base form fields shared by all dimension types ───────────────

function BaseFields({ form, setForm, errors }: {
  form: Partial<DimBase>;
  setForm: (f: Partial<DimBase>) => void;
  errors: Record<string, string>;
}) {
  return (
    <>
      <div className="grid grid-cols-2 gap-4">
        <FormField label="Code" required error={errors.code}>
          <input
            type="text"
            className="input-field uppercase"
            value={form.code ?? ''}
            onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })}
            placeholder="e.g. EFCC"
          />
        </FormField>
        <FormField label="Sort Order" error={errors.sort_order}>
          <input
            type="number"
            className="input-field"
            value={form.sort_order ?? 0}
            onChange={(e) => setForm({ ...form, sort_order: Number(e.target.value) })}
          />
        </FormField>
      </div>
      <FormField label="Name" required error={errors.name}>
        <input
          type="text"
          className="input-field"
          value={form.name ?? ''}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
          placeholder="Full name"
        />
      </FormField>
      <div className="flex items-center gap-2">
        <input
          type="checkbox"
          id="is_active"
          checked={form.is_active ?? true}
          onChange={(e) => setForm({ ...form, is_active: e.target.checked })}
          className="h-4 w-4 rounded border-gray-300 text-primary-600"
        />
        <label htmlFor="is_active" className="text-sm font-medium text-gray-700">Active</label>
      </div>
    </>
  );
}

// ── Generic dimension tab component ─────────────────────────────

function DimTabContent<T extends DimBase>({
  queryKey,
  service,
  extraColumns,
  extraFormFields,
  emptyForm,
  modalSize = 'md',
}: {
  queryKey: string;
  service: {
    list: (p?: Record<string, string>) => Promise<T[]>;
    create: (p: Partial<T>) => Promise<T>;
    update: (id: number, p: Partial<T>) => Promise<T>;
  };
  extraColumns?: Column<T & { id: number }>[];
  extraFormFields?: (form: Partial<T>, setForm: (f: Partial<T>) => void, errors: Record<string, string>) => React.ReactNode;
  emptyForm: () => Partial<T>;
  modalSize?: 'sm' | 'md' | 'lg';
}) {
  const queryClient = useQueryClient();
  const [showCreate, setShowCreate] = useState(false);
  const [editing, setEditing] = useState<T | null>(null);
  const [form, setForm] = useState<Partial<T>>(emptyForm());
  const [errors, setErrors] = useState<Record<string, string>>({});

  const { data, isLoading } = useQuery({
    queryKey: [queryKey],
    queryFn: () => service.list(),
  });

  const handleError = (err: unknown) => {
    const data = (err as { response?: { data?: Record<string, string[]> } })?.response?.data;
    if (data) {
      const flat: Record<string, string> = {};
      for (const [k, v] of Object.entries(data)) {
        flat[k] = Array.isArray(v) ? v[0] : String(v);
      }
      setErrors(flat);
    }
  };

  const createMutation = useMutation({
    mutationFn: (payload: Partial<T>) => service.create(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [queryKey] });
      queryClient.invalidateQueries({ queryKey: ['dimensions'] });
      setShowCreate(false);
      setForm(emptyForm());
      setErrors({});
    },
    onError: handleError,
  });

  const editMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: Partial<T> }) =>
      service.update(id, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [queryKey] });
      queryClient.invalidateQueries({ queryKey: ['dimensions'] });
      setEditing(null);
      setErrors({});
    },
    onError: handleError,
  });

  const baseColumns: Column<T & { id: number }>[] = [
    { key: 'code', header: 'Code' },
    { key: 'name', header: 'Name' },
    {
      key: 'is_active',
      header: 'Status',
      render: (row) => <ActiveBadge active={row.is_active} />,
    },
    { key: 'sort_order', header: 'Order' },
    ...(extraColumns ?? []),
    {
      key: 'actions',
      header: '',
      render: (row) => (
        <button
          onClick={(e) => { e.stopPropagation(); setEditing(row); setForm({ ...row }); setErrors({}); }}
          className="text-xs font-medium text-primary-600 hover:text-primary-800"
        >
          Edit
        </button>
      ),
    },
  ];

  return (
    <div>
      <div className="flex justify-end mb-4">
        <button
          onClick={() => { setShowCreate(true); setForm(emptyForm()); setErrors({}); }}
          className="btn-primary text-sm"
        >
          + Add New
        </button>
      </div>

      <DataTable
        columns={baseColumns}
        data={(data ?? []) as Array<T & { id: number }>}
        isLoading={isLoading}
        emptyMessage="No records found"
      />

      {/* Create Modal */}
      <Modal isOpen={showCreate} onClose={() => { setShowCreate(false); setErrors({}); }} title="Add New Record" size={modalSize}>
        <div className="space-y-4">
          <BaseFields form={form} setForm={(f) => setForm(f as Partial<T>)} errors={errors} />
          {extraFormFields?.(form, setForm, errors)}
          {errors.non_field_errors && <p className="text-sm text-red-600">{errors.non_field_errors}</p>}
          <div className="flex justify-end gap-3 pt-2">
            <button className="btn-secondary" onClick={() => { setShowCreate(false); setErrors({}); }}>Cancel</button>
            <button className="btn-primary" onClick={() => createMutation.mutate(form)} disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Creating...' : 'Create'}
            </button>
          </div>
        </div>
      </Modal>

      {/* Edit Modal */}
      <Modal isOpen={!!editing} onClose={() => { setEditing(null); setErrors({}); }} title={`Edit — ${editing?.name}`} size={modalSize}>
        <div className="space-y-4">
          <BaseFields form={form} setForm={(f) => setForm(f as Partial<T>)} errors={errors} />
          {extraFormFields?.(form, setForm, errors)}
          {errors.non_field_errors && <p className="text-sm text-red-600">{errors.non_field_errors}</p>}
          <div className="flex justify-end gap-3 pt-2">
            <button className="btn-secondary" onClick={() => { setEditing(null); setErrors({}); }}>Cancel</button>
            <button
              className="btn-primary"
              onClick={() => editing && editMutation.mutate({ id: editing.id, payload: form })}
              disabled={editMutation.isPending}
            >
              {editMutation.isPending ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

// ── Main Page ────────────────────────────────────────────────────

export function DimensionManagementPage() {
  const [tab, setTab] = useState<DimTab>('agencies');

  const renderTab = () => {
    switch (tab) {

      case 'agencies':
        return (
          <DimTabContent<DimAgency>
            queryKey="dim-agencies"
            service={agencyService}
            modalSize="lg"
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, abbreviation: '', agency_type: 'LEA', parent_ministry: '', contact_email: '' })}
            extraColumns={[
              { key: 'abbreviation', header: 'Abbrev.' },
              { key: 'agency_type', header: 'Type' },
            ]}
            extraFormFields={(form, setForm) => (
              <>
                <div className="grid grid-cols-2 gap-4">
                  <FormField label="Abbreviation">
                    <input type="text" className="input-field uppercase"
                      value={(form as Partial<DimAgency>).abbreviation ?? ''}
                      onChange={(e) => setForm({ ...form, abbreviation: e.target.value.toUpperCase() })}
                      placeholder="e.g. EFCC" />
                  </FormField>
                  <FormField label="Agency Type">
                    <select className="input-field"
                      value={(form as Partial<DimAgency>).agency_type ?? 'LEA'}
                      onChange={(e) => setForm({ ...form, agency_type: e.target.value as DimAgency['agency_type'] })}>
                      {AGENCY_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
                    </select>
                  </FormField>
                </div>
                <FormField label="Parent Ministry">
                  <input type="text" className="input-field"
                    value={(form as Partial<DimAgency>).parent_ministry ?? ''}
                    onChange={(e) => setForm({ ...form, parent_ministry: e.target.value })}
                    placeholder="e.g. Ministry of Finance" />
                </FormField>
                <FormField label="Contact Email">
                  <input type="email" className="input-field"
                    value={(form as Partial<DimAgency>).contact_email ?? ''}
                    onChange={(e) => setForm({ ...form, contact_email: e.target.value })}
                    placeholder="contact@agency.gov.ng" />
                </FormField>
              </>
            )}
          />
        );

      case 'months':
        return (
          <DimTabContent<DimMonth>
            queryKey="dim-months"
            service={monthService}
            modalSize="lg"
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, year: new Date().getFullYear(), month: 1, quarter: 1, is_locked: false, submission_deadline: null })}
            extraColumns={[
              { key: 'year', header: 'Year' },
              { key: 'month', header: 'Month' },
              {
                key: 'is_locked', header: 'Locked',
                render: (row) => (
                  <span className={`text-xs font-medium ${(row as DimMonth).is_locked ? 'text-red-600' : 'text-gray-400'}`}>
                    {(row as DimMonth).is_locked ? 'Locked' : 'Open'}
                  </span>
                ),
              },
            ]}
            extraFormFields={(form, setForm) => (
              <>
                <div className="grid grid-cols-3 gap-4">
                  <FormField label="Year">
                    <input type="number" className="input-field"
                      value={(form as Partial<DimMonth>).year ?? new Date().getFullYear()}
                      onChange={(e) => setForm({ ...form, year: Number(e.target.value) })} />
                  </FormField>
                  <FormField label="Month (1-12)">
                    <input type="number" min={1} max={12} className="input-field"
                      value={(form as Partial<DimMonth>).month ?? 1}
                      onChange={(e) => setForm({ ...form, month: Number(e.target.value) })} />
                  </FormField>
                  <FormField label="Quarter (1-4)">
                    <input type="number" min={1} max={4} className="input-field"
                      value={(form as Partial<DimMonth>).quarter ?? 1}
                      onChange={(e) => setForm({ ...form, quarter: Number(e.target.value) })} />
                  </FormField>
                </div>
                <FormField label="Submission Deadline">
                  <input type="date" className="input-field"
                    value={(form as Partial<DimMonth>).submission_deadline ?? ''}
                    onChange={(e) => setForm({ ...form, submission_deadline: e.target.value || null })} />
                </FormField>
                <div className="flex items-center gap-2">
                  <input type="checkbox" id="is_locked"
                    checked={(form as Partial<DimMonth>).is_locked ?? false}
                    onChange={(e) => setForm({ ...form, is_locked: e.target.checked })}
                    className="h-4 w-4 rounded border-gray-300" />
                  <label htmlFor="is_locked" className="text-sm font-medium text-gray-700">Locked (prevents new submissions)</label>
                </div>
              </>
            )}
          />
        );

      case 'sectors':
        return (
          <DimTabContent<DimSector>
            queryKey="dim-sectors"
            service={sectorService}
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, description: '' })}
            extraFormFields={(form, setForm) => (
              <FormField label="Description">
                <textarea className="input-field h-20"
                  value={(form as Partial<DimSector>).description ?? ''}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                  placeholder="Brief description of this sector" />
              </FormField>
            )}
          />
        );

      case 'offences':
        return (
          <DimTabContent<DimPredicateOffence>
            queryKey="dim-offences"
            service={predicateOffenceService}
            modalSize="lg"
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, fatf_category: '', description: '' })}
            extraColumns={[{ key: 'fatf_category', header: 'FATF Category' }]}
            extraFormFields={(form, setForm) => (
              <>
                <FormField label="FATF Category">
                  <input type="text" className="input-field"
                    value={(form as Partial<DimPredicateOffence>).fatf_category ?? ''}
                    onChange={(e) => setForm({ ...form, fatf_category: e.target.value })}
                    placeholder="e.g. Corruption" />
                </FormField>
                <FormField label="Description">
                  <textarea className="input-field h-20"
                    value={(form as Partial<DimPredicateOffence>).description ?? ''}
                    onChange={(e) => setForm({ ...form, description: e.target.value })} />
                </FormField>
              </>
            )}
          />
        );

      case 'ml_classifications':
        return (
          <DimTabContent<DimMLClassification>
            queryKey="dim-ml-classifications"
            service={mlClassificationService}
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, description: '' })}
            extraFormFields={(form, setForm) => (
              <FormField label="Description">
                <textarea className="input-field h-20"
                  value={(form as Partial<DimMLClassification>).description ?? ''}
                  onChange={(e) => setForm({ ...form, description: e.target.value })} />
              </FormField>
            )}
          />
        );

      case 'sanction_types':
        return (
          <DimTabContent<DimSanctionType>
            queryKey="dim-sanction-types"
            service={sanctionTypeService}
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, description: '' })}
            extraFormFields={(form, setForm) => (
              <FormField label="Description">
                <textarea className="input-field h-20"
                  value={(form as Partial<DimSanctionType>).description ?? ''}
                  onChange={(e) => setForm({ ...form, description: e.target.value })} />
              </FormField>
            )}
          />
        );

      case 'asset_types':
        return (
          <DimTabContent<DimAssetType>
            queryKey="dim-asset-types"
            service={assetTypeService}
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, description: '' })}
            extraFormFields={(form, setForm) => (
              <FormField label="Description">
                <textarea className="input-field h-20"
                  value={(form as Partial<DimAssetType>).description ?? ''}
                  onChange={(e) => setForm({ ...form, description: e.target.value })} />
              </FormField>
            )}
          />
        );

      case 'risk_categories':
        return (
          <DimTabContent<DimRiskCategory>
            queryKey="dim-risk-categories"
            service={riskCategoryService}
            emptyForm={() => ({ code: '', name: '', is_active: true, sort_order: 0, risk_level: 'LOW', description: '' })}
            extraColumns={[{ key: 'risk_level', header: 'Risk Level' }]}
            extraFormFields={(form, setForm) => (
              <>
                <FormField label="Risk Level">
                  <select className="input-field"
                    value={(form as Partial<DimRiskCategory>).risk_level ?? 'LOW'}
                    onChange={(e) => setForm({ ...form, risk_level: e.target.value as DimRiskCategory['risk_level'] })}>
                    {RISK_LEVELS.map((l) => <option key={l} value={l}>{l.replace('_', ' ')}</option>)}
                  </select>
                </FormField>
                <FormField label="Description">
                  <textarea className="input-field h-20"
                    value={(form as Partial<DimRiskCategory>).description ?? ''}
                    onChange={(e) => setForm({ ...form, description: e.target.value })} />
                </FormField>
              </>
            )}
          />
        );
    }
  };

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Dimension Management</h1>
        <p className="text-sm text-gray-500 mt-0.5">Manage reference data used across the portal</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 border-b overflow-x-auto">
        {TABS.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors whitespace-nowrap ${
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
        {renderTab()}
      </div>
    </div>
  );
}

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../services/api';
import { DataTable, type Column } from '../components/ui/DataTable';
import { Modal } from '../components/ui/Modal';
import { FormField } from '../components/ui/FormField';
import { useAgencies } from '../hooks/useDimensions';
import type { User } from '../types/auth';

// ── Types ────────────────────────────────────────────────────────

interface CreateUserPayload {
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: string;
  agency_id: number | null;
  phone: string;
  designation: string;
  password: string;
  is_active: boolean;
}

interface EditUserPayload {
  email: string;
  first_name: string;
  last_name: string;
  agency_id: number | null;
  phone: string;
  designation: string;
}

const ROLE_OPTIONS = [
  { value: 'national_admin', label: 'National Admin' },
  { value: 'agency_admin', label: 'Agency Admin' },
  { value: 'agency_analyst', label: 'Agency Analyst' },
  { value: 'viewer', label: 'Viewer' },
];

const roleBadgeColors: Record<string, string> = {
  national_admin: 'bg-purple-100 text-purple-700',
  agency_admin: 'bg-blue-100 text-blue-700',
  agency_analyst: 'bg-green-100 text-green-700',
  viewer: 'bg-gray-100 text-gray-700',
};

const emptyCreateForm = (): CreateUserPayload => ({
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  role: 'agency_analyst',
  agency_id: null,
  phone: '',
  designation: '',
  password: '',
  is_active: true,
});

// ── Main Component ───────────────────────────────────────────────

export function UserManagementPage() {
  const queryClient = useQueryClient();
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [createForm, setCreateForm] = useState<CreateUserPayload>(emptyCreateForm());
  const [editForm, setEditForm] = useState<EditUserPayload | null>(null);
  const [formErrors, setFormErrors] = useState<Record<string, string>>({});

  // ── Queries ──────────────────────────────────────────────────

  const { data: usersData, isLoading } = useQuery({
    queryKey: ['users'],
    queryFn: async () => {
      const { data } = await api.get('/auth/users/');
      return (data.results ?? data) as User[];
    },
  });

  const { data: agencies } = useAgencies();

  // ── Mutations ────────────────────────────────────────────────

  const createMutation = useMutation({
    mutationFn: (payload: CreateUserPayload) => api.post('/auth/users/', payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
      setShowCreateModal(false);
      setCreateForm(emptyCreateForm());
      setFormErrors({});
    },
    onError: (err: unknown) => {
      const errors = (err as { response?: { data?: Record<string, string[]> } })?.response?.data;
      if (errors) {
        const flat: Record<string, string> = {};
        for (const [key, val] of Object.entries(errors)) {
          flat[key] = Array.isArray(val) ? val[0] : String(val);
        }
        setFormErrors(flat);
      }
    },
  });

  const editMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: EditUserPayload }) =>
      api.patch(`/auth/users/${id}/`, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
      setEditingUser(null);
      setEditForm(null);
      setFormErrors({});
    },
    onError: (err: unknown) => {
      const errors = (err as { response?: { data?: Record<string, string[]> } })?.response?.data;
      if (errors) {
        const flat: Record<string, string> = {};
        for (const [key, val] of Object.entries(errors)) {
          flat[key] = Array.isArray(val) ? val[0] : String(val);
        }
        setFormErrors(flat);
      }
    },
  });

  const toggleActiveMutation = useMutation({
    mutationFn: ({ id, is_active }: { id: number; is_active: boolean }) =>
      api.patch(`/auth/users/${id}/`, { is_active }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['users'] }),
  });

  // ── Handlers ─────────────────────────────────────────────────

  const handleOpenEdit = (user: User) => {
    setEditingUser(user);
    setEditForm({
      email: user.email,
      first_name: user.first_name,
      last_name: user.last_name,
      agency_id: user.agency?.id ?? null,
      phone: user.phone,
      designation: user.designation,
    });
    setFormErrors({});
  };

  const handleCreateSubmit = () => {
    // Basic client-side validation
    const errs: Record<string, string> = {};
    if (!createForm.username.trim()) errs.username = 'Username is required';
    if (!createForm.password || createForm.password.length < 8)
      errs.password = 'Password must be at least 8 characters';
    if (!createForm.role) errs.role = 'Role is required';
    if (Object.keys(errs).length) { setFormErrors(errs); return; }

    createMutation.mutate(createForm);
  };

  const handleEditSubmit = () => {
    if (!editingUser || !editForm) return;
    editMutation.mutate({ id: editingUser.id, payload: editForm });
  };

  // ── Table columns ─────────────────────────────────────────────

  const columns: Column<User>[] = [
    { key: 'username', header: 'Username' },
    {
      key: 'name',
      header: 'Full Name',
      render: (row) => `${row.first_name} ${row.last_name}`.trim() || '—',
    },
    { key: 'email', header: 'Email' },
    {
      key: 'role',
      header: 'Role',
      render: (row) => (
        <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${roleBadgeColors[row.role] ?? 'bg-gray-100 text-gray-700'}`}>
          {ROLE_OPTIONS.find((r) => r.value === row.role)?.label ?? row.role}
        </span>
      ),
    },
    {
      key: 'agency',
      header: 'Agency',
      render: (row) => row.agency?.abbreviation ?? <span className="text-gray-400">—</span>,
    },
    {
      key: 'is_active',
      header: 'Status',
      render: (row) => (
        <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${row.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-600'}`}>
          {row.is_active ? 'Active' : 'Inactive'}
        </span>
      ),
    },
    {
      key: 'actions',
      header: '',
      render: (row) => (
        <div className="flex items-center gap-2">
          <button
            onClick={(e) => { e.stopPropagation(); handleOpenEdit(row); }}
            className="text-xs font-medium text-primary-600 hover:text-primary-800"
          >
            Edit
          </button>
          <span className="text-gray-300">|</span>
          <button
            onClick={(e) => {
              e.stopPropagation();
              toggleActiveMutation.mutate({ id: row.id, is_active: !row.is_active });
            }}
            className={`text-xs font-medium ${row.is_active ? 'text-red-500 hover:text-red-700' : 'text-green-600 hover:text-green-800'}`}
          >
            {row.is_active ? 'Deactivate' : 'Activate'}
          </button>
        </div>
      ),
    },
  ];

  // ── Render ───────────────────────────────────────────────────

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">User Management</h1>
          <p className="text-sm text-gray-500 mt-0.5">
            {usersData?.length ?? 0} user{usersData?.length !== 1 ? 's' : ''} registered
          </p>
        </div>
        <button onClick={() => { setShowCreateModal(true); setFormErrors({}); }} className="btn-primary">
          + New User
        </button>
      </div>

      {/* Table */}
      <div className="card">
        <DataTable
          columns={columns}
          data={(usersData as User[]) ?? []}
          isLoading={isLoading}
          emptyMessage="No users found"
        />
      </div>

      {/* ── Create User Modal ── */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => { setShowCreateModal(false); setCreateForm(emptyCreateForm()); setFormErrors({}); }}
        title="Create New User"
        size="lg"
      >
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <FormField label="First Name" error={formErrors.first_name}>
              <input
                type="text"
                className="input-field"
                value={createForm.first_name}
                onChange={(e) => setCreateForm({ ...createForm, first_name: e.target.value })}
                placeholder="First name"
              />
            </FormField>
            <FormField label="Last Name" error={formErrors.last_name}>
              <input
                type="text"
                className="input-field"
                value={createForm.last_name}
                onChange={(e) => setCreateForm({ ...createForm, last_name: e.target.value })}
                placeholder="Last name"
              />
            </FormField>
          </div>

          <FormField label="Username" required error={formErrors.username}>
            <input
              type="text"
              className="input-field"
              value={createForm.username}
              onChange={(e) => setCreateForm({ ...createForm, username: e.target.value })}
              placeholder="Unique username"
            />
          </FormField>

          <FormField label="Email" error={formErrors.email}>
            <input
              type="email"
              className="input-field"
              value={createForm.email}
              onChange={(e) => setCreateForm({ ...createForm, email: e.target.value })}
              placeholder="user@agency.gov.ng"
            />
          </FormField>

          <FormField label="Password" required error={formErrors.password}>
            <input
              type="password"
              className="input-field"
              value={createForm.password}
              onChange={(e) => setCreateForm({ ...createForm, password: e.target.value })}
              placeholder="Minimum 8 characters"
            />
          </FormField>

          <div className="grid grid-cols-2 gap-4">
            <FormField label="Role" required error={formErrors.role}>
              <select
                className="input-field"
                value={createForm.role}
                onChange={(e) => setCreateForm({ ...createForm, role: e.target.value })}
              >
                {ROLE_OPTIONS.map((r) => (
                  <option key={r.value} value={r.value}>{r.label}</option>
                ))}
              </select>
            </FormField>

            <FormField label="Agency" error={formErrors.agency_id}>
              <select
                className="input-field"
                value={createForm.agency_id ?? ''}
                onChange={(e) => setCreateForm({ ...createForm, agency_id: e.target.value ? Number(e.target.value) : null })}
              >
                <option value="">— None (National Admin) —</option>
                {(agencies ?? []).map((a) => (
                  <option key={a.id} value={a.id}>{a.name} ({a.abbreviation})</option>
                ))}
              </select>
            </FormField>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <FormField label="Phone" error={formErrors.phone}>
              <input
                type="text"
                className="input-field"
                value={createForm.phone}
                onChange={(e) => setCreateForm({ ...createForm, phone: e.target.value })}
                placeholder="+234..."
              />
            </FormField>
            <FormField label="Designation" error={formErrors.designation}>
              <input
                type="text"
                className="input-field"
                value={createForm.designation}
                onChange={(e) => setCreateForm({ ...createForm, designation: e.target.value })}
                placeholder="e.g. Senior Analyst"
              />
            </FormField>
          </div>

          {formErrors.non_field_errors && (
            <p className="text-sm text-red-600">{formErrors.non_field_errors}</p>
          )}

          <div className="flex justify-end gap-3 pt-2">
            <button
              className="btn-secondary"
              onClick={() => { setShowCreateModal(false); setCreateForm(emptyCreateForm()); setFormErrors({}); }}
            >
              Cancel
            </button>
            <button
              className="btn-primary"
              onClick={handleCreateSubmit}
              disabled={createMutation.isPending}
            >
              {createMutation.isPending ? 'Creating...' : 'Create User'}
            </button>
          </div>
        </div>
      </Modal>

      {/* ── Edit User Modal ── */}
      <Modal
        isOpen={!!editingUser}
        onClose={() => { setEditingUser(null); setEditForm(null); setFormErrors({}); }}
        title={`Edit User — ${editingUser?.username}`}
        size="lg"
      >
        {editForm && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <FormField label="First Name" error={formErrors.first_name}>
                <input
                  type="text"
                  className="input-field"
                  value={editForm.first_name}
                  onChange={(e) => setEditForm({ ...editForm, first_name: e.target.value })}
                />
              </FormField>
              <FormField label="Last Name" error={formErrors.last_name}>
                <input
                  type="text"
                  className="input-field"
                  value={editForm.last_name}
                  onChange={(e) => setEditForm({ ...editForm, last_name: e.target.value })}
                />
              </FormField>
            </div>

            <FormField label="Email" error={formErrors.email}>
              <input
                type="email"
                className="input-field"
                value={editForm.email}
                onChange={(e) => setEditForm({ ...editForm, email: e.target.value })}
              />
            </FormField>

            <FormField label="Agency" error={formErrors.agency_id}>
              <select
                className="input-field"
                value={editForm.agency_id ?? ''}
                onChange={(e) => setEditForm({ ...editForm, agency_id: e.target.value ? Number(e.target.value) : null })}
              >
                <option value="">— None (National Admin) —</option>
                {(agencies ?? []).map((a) => (
                  <option key={a.id} value={a.id}>{a.name} ({a.abbreviation})</option>
                ))}
              </select>
            </FormField>

            <div className="grid grid-cols-2 gap-4">
              <FormField label="Phone" error={formErrors.phone}>
                <input
                  type="text"
                  className="input-field"
                  value={editForm.phone}
                  onChange={(e) => setEditForm({ ...editForm, phone: e.target.value })}
                />
              </FormField>
              <FormField label="Designation" error={formErrors.designation}>
                <input
                  type="text"
                  className="input-field"
                  value={editForm.designation}
                  onChange={(e) => setEditForm({ ...editForm, designation: e.target.value })}
                />
              </FormField>
            </div>

            {formErrors.non_field_errors && (
              <p className="text-sm text-red-600">{formErrors.non_field_errors}</p>
            )}

            <div className="flex justify-end gap-3 pt-2">
              <button
                className="btn-secondary"
                onClick={() => { setEditingUser(null); setEditForm(null); setFormErrors({}); }}
              >
                Cancel
              </button>
              <button
                className="btn-primary"
                onClick={handleEditSubmit}
                disabled={editMutation.isPending}
              >
                {editMutation.isPending ? 'Saving...' : 'Save Changes'}
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

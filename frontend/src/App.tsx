import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useEffect } from 'react';
import { useAuthStore } from './store/authStore';
import { AppShell } from './components/layout/AppShell';
import { LoginPage } from './pages/LoginPage';
import { DashboardPage } from './pages/DashboardPage';
import { SubmissionListPage } from './pages/SubmissionListPage';
import { SubmissionCreatePage } from './pages/SubmissionCreatePage';
import { SubmissionDetailPage } from './pages/SubmissionDetailPage';
import { DataEntryPage } from './pages/DataEntryPage';
import { CSVUploadPage } from './pages/CSVUploadPage';
import { ReviewQueuePage } from './pages/ReviewQueuePage';
import { ReviewDetailPage } from './pages/ReviewDetailPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { TrendsPage } from './pages/TrendsPage';
import { SubmissionCalendarPage } from './pages/SubmissionCalendarPage';
import { DimensionManagementPage } from './pages/DimensionManagementPage';
import { UserManagementPage } from './pages/UserManagementPage';
import { AuditLogPage } from './pages/AuditLogPage';
import { ReportsPage } from './pages/ReportsPage';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function AdminRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, user } = useAuthStore();
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  if (user && user.role !== 'national_admin') return <Navigate to="/" replace />;
  return <>{children}</>;
}

export default function App() {
  const { loadUser, isAuthenticated } = useAuthStore();

  useEffect(() => {
    if (isAuthenticated) loadUser();
  }, []);  // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<ProtectedRoute><AppShell /></ProtectedRoute>}>
          <Route index element={<DashboardPage />} />
          <Route path="submissions" element={<SubmissionListPage />} />
          <Route path="submissions/new" element={<SubmissionCreatePage />} />
          <Route path="submissions/:id" element={<SubmissionDetailPage />} />
          <Route path="submissions/:id/data-entry" element={<DataEntryPage />} />
          <Route path="submissions/:id/upload-csv" element={<CSVUploadPage />} />
          <Route path="review" element={<AdminRoute><ReviewQueuePage /></AdminRoute>} />
          <Route path="review/:id" element={<AdminRoute><ReviewDetailPage /></AdminRoute>} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="trends" element={<TrendsPage />} />
          <Route path="calendar" element={<SubmissionCalendarPage />} />
          <Route path="dimensions" element={<AdminRoute><DimensionManagementPage /></AdminRoute>} />
          <Route path="users" element={<AdminRoute><UserManagementPage /></AdminRoute>} />
          <Route path="audit" element={<AdminRoute><AuditLogPage /></AdminRoute>} />
          <Route path="/reports" element={<ReportsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

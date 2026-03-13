import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useAuthStore } from '../store/authStore';
import { loginSchema, type LoginFormData } from '../utils/validators';
import { FormField } from '../components/ui/FormField';

export function LoginPage() {
  const navigate = useNavigate();
  const { login, isLoading, error, clearError } = useAuthStore();
  const { register, handleSubmit, formState: { errors } } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (data: LoginFormData) => {
    try {
      await login(data.username, data.password);
      navigate('/');
    } catch {
      // error is set in store
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-900 to-primary-700 px-4">
      <div className="max-w-md w-full">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-white">AML/CFT Portal</h1>
          <p className="text-primary-200 mt-2">National Statistical Data Management System</p>
        </div>
        <div className="card">
          <h2 className="text-xl font-semibold mb-6 text-center">Sign In</h2>
          {error && (
            <div className="bg-danger-50 text-danger-600 p-3 rounded-lg mb-4 text-sm">
              {error}
            </div>
          )}
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <FormField label="Username" error={errors.username?.message} required>
              <input
                {...register('username')}
                type="text"
                className="input-field"
                placeholder="Enter your username"
                autoFocus
                onChange={() => clearError()}
              />
            </FormField>
            <FormField label="Password" error={errors.password?.message} required>
              <input
                {...register('password')}
                type="password"
                className="input-field"
                placeholder="Enter your password"
              />
            </FormField>
            <button
              type="submit"
              disabled={isLoading}
              className="btn-primary w-full"
            >
              {isLoading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>
        </div>
        <p className="text-primary-300 text-xs text-center mt-6">
          Nigeria Financial Intelligence Unit (NFIU)
        </p>
      </div>
    </div>
  );
}

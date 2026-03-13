import type { ValidationError } from '../../types/submission';

interface ValidationErrorsProps {
  errors: ValidationError[];
}

export function ValidationErrors({ errors }: ValidationErrorsProps) {
  if (!errors.length) return null;

  const errs = errors.filter((e) => e.severity === 'error');
  const warns = errors.filter((e) => e.severity === 'warning');

  return (
    <div className="space-y-3">
      {errs.length > 0 && (
        <div className="bg-danger-50 border border-red-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-danger-600 mb-2">
            Errors ({errs.length})
          </h4>
          <ul className="space-y-1">
            {errs.map((e, i) => (
              <li key={i} className="text-sm text-red-700">
                {e.row !== null && <span className="font-mono">Row {e.row}: </span>}
                {e.message}
              </li>
            ))}
          </ul>
        </div>
      )}
      {warns.length > 0 && (
        <div className="bg-warning-50 border border-yellow-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-warning-600 mb-2">
            Warnings ({warns.length})
          </h4>
          <ul className="space-y-1">
            {warns.map((e, i) => (
              <li key={i} className="text-sm text-yellow-700">
                {e.row !== null && <span className="font-mono">Row {e.row}: </span>}
                {e.message}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

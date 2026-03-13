import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { useUploadCSV } from '../../hooks/useSubmissions';

interface CSVUploaderProps {
  submissionId: number;
  onSuccess?: (rowsParsed: number) => void;
}

export function CSVUploader({ submissionId, onSuccess }: CSVUploaderProps) {
  const uploadMutation = useUploadCSV();
  const [uploadResult, setUploadResult] = useState<{ rows_parsed: number; errors: unknown[] } | null>(null);

  const onDrop = useCallback(
    (accepted: File[]) => {
      const file = accepted[0];
      if (!file) return;
      uploadMutation.mutate(
        { submissionId, file },
        {
          onSuccess: (data) => {
            setUploadResult(data);
            onSuccess?.(data.rows_parsed);
          },
        }
      );
    },
    [submissionId, uploadMutation, onSuccess]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  });

  return (
    <div>
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
          isDragActive ? 'border-primary-500 bg-primary-50' : 'border-gray-300 hover:border-gray-400'
        }`}
      >
        <input {...getInputProps()} />
        {uploadMutation.isPending ? (
          <p className="text-gray-500">Uploading and parsing...</p>
        ) : isDragActive ? (
          <p className="text-primary-600 font-medium">Drop the CSV file here</p>
        ) : (
          <div>
            <p className="text-gray-600 font-medium">Drag & drop a CSV file here</p>
            <p className="text-gray-400 text-sm mt-1">or click to select a file</p>
          </div>
        )}
      </div>

      {uploadResult && (
        <div className="mt-4">
          <p className="text-sm text-accent-600 font-medium">
            Successfully parsed {uploadResult.rows_parsed} rows
          </p>
          {(uploadResult.errors as Array<{ message: string }>).length > 0 && (
            <div className="mt-2 bg-warning-50 border border-yellow-200 rounded-lg p-3">
              <p className="text-sm font-medium text-warning-600 mb-1">Parse warnings:</p>
              {(uploadResult.errors as Array<{ message: string }>).map((e, i) => (
                <p key={i} className="text-xs text-yellow-700">{e.message}</p>
              ))}
            </div>
          )}
        </div>
      )}

      {uploadMutation.isError && (
        <p className="mt-2 text-sm text-danger-600">Upload failed. Please try again.</p>
      )}
    </div>
  );
}

import { AlertCircle } from "lucide-react";

export default function ErrorMessage({ message, onRetry }) {
  if (!message) return null;

  return (
    <div className="error-message" role="alert">
      <AlertCircle size={18} aria-hidden="true" />
      <p>{message}</p>
      {onRetry && (
        <button type="button" className="button subtle" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  );
}

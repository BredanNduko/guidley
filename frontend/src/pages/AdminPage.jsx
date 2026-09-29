import { RefreshCw } from "lucide-react";
import { useCallback, useEffect, useState } from "react";

import DocumentCard from "../components/DocumentCard.jsx";
import ErrorMessage from "../components/ErrorMessage.jsx";
import LoadingState from "../components/LoadingState.jsx";
import MetricsCard from "../components/MetricsCard.jsx";
import UploadDocument from "../components/UploadDocument.jsx";
import {
  deleteDocument,
  getDocuments,
  getHealth,
  getMetrics,
  reindexDocuments,
  uploadDocument,
} from "../services/api.js";

function formatSeconds(value) {
  const number = Number(value) || 0;
  return `${number.toFixed(2)}s`;
}

export default function AdminPage() {
  const [documents, setDocuments] = useState([]);
  const [documentsLoading, setDocumentsLoading] = useState(true);
  const [documentsError, setDocumentsError] = useState("");

  const [health, setHealth] = useState(null);
  const [metrics, setMetrics] = useState(null);

  const [uploading, setUploading] = useState(false);
  const [deletingFile, setDeletingFile] = useState("");
  const [reindexing, setReindexing] = useState(false);

  const [status, setStatus] = useState("");
  const [actionError, setActionError] = useState("");

  const loadDocuments = useCallback(async () => {
    setDocumentsLoading(true);
    setDocumentsError("");

    try {
      const data = await getDocuments();
      setDocuments(Array.isArray(data) ? data : (data.documents ?? []));
    } catch (error) {
      setDocumentsError(error.message);
    } finally {
      setDocumentsLoading(false);
    }
  }, []);

  const loadStatus = useCallback(async () => {
    try {
      setHealth(await getHealth());
    } catch {
      setHealth(null);
    }

    try {
      setMetrics(await getMetrics());
    } catch {
      setMetrics(null);
    }
  }, []);

  useEffect(() => {
    loadDocuments();
    loadStatus();
  }, [loadDocuments, loadStatus]);

  async function handleUpload(file) {
    setUploading(true);
    setStatus("");
    setActionError("");

    try {
      const data = await uploadDocument(file);
      const chunks = data.chunk_count ?? data.chunks ?? 0;
      setStatus(`Uploaded ${file.name} — ${chunks} chunks indexed.`);
      await loadDocuments();
      await loadStatus();
    } catch (error) {
      setActionError(error.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(filename) {
    const confirmed = window.confirm(`Delete ${filename}? This cannot be undone.`);
    if (!confirmed) return;

    setDeletingFile(filename);
    setStatus("");
    setActionError("");

    try {
      await deleteDocument(filename);
      setStatus(`Deleted ${filename}.`);
      await loadDocuments();
      await loadStatus();
    } catch (error) {
      setActionError(error.message);
    } finally {
      setDeletingFile("");
    }
  }

  async function handleReindex() {
    setReindexing(true);
    setStatus("");
    setActionError("");

    try {
      const data = await reindexDocuments();
      setStatus(
        `Re-indexed ${data.document_count ?? 0} documents and ${data.chunk_count ?? 0} chunks.`
      );
      await loadDocuments();
      await loadStatus();
    } catch (error) {
      setActionError(error.message);
    } finally {
      setReindexing(false);
    }
  }

  const totalChunks = documents.reduce(
    (total, item) => total + (item.chunk_count ?? item.chunks ?? 0),
    0
  );

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1 className="page-title">Admin</h1>
          <p className="muted">Manage the documents behind Guidely.</p>
        </div>

        <button
          type="button"
          className="button primary"
          onClick={handleReindex}
          disabled={reindexing}
        >
          <RefreshCw size={14} aria-hidden="true" />
          {reindexing ? "Re-indexing..." : "Re-index documents"}
        </button>
      </header>

      {status && (
        <p className="status-message" role="status">
          {status}
        </p>
      )}
      <ErrorMessage message={actionError} />
      {reindexing && <LoadingState message="Re-indexing documents..." />}

      <section className="card status-card" aria-label="System status">
        <h2 className="section-title">System Status</h2>
        <p className={health ? "status-healthy" : "status-down"}>
          {health ? "\u25CF Backend healthy" : "\u25CF Backend unreachable"}
        </p>
        {health && (
          <ul className="status-list">
            <li>Documents: {health.documents ?? documents.length}</li>
            <li>Chunks: {health.chunks ?? totalChunks}</li>
            {"ai_configured" in health && (
              <li>AI configured: {health.ai_configured ? "Yes" : "No"}</li>
            )}
          </ul>
        )}
      </section>

      {metrics && (
        <section aria-label="Metrics">
          <h2 className="section-title">Metrics</h2>
          <div className="metrics-grid">
            <MetricsCard label="Queries" value={metrics.queries ?? 0} />
            <MetricsCard
              label="Median Response"
              value={formatSeconds(metrics.median_latency)}
            />
            <MetricsCard
              label="P95 Response"
              value={formatSeconds(metrics.p95_latency)}
            />
          </div>
        </section>
      )}

      <section aria-label="Upload">
        <h2 className="section-title">Upload document</h2>
        <UploadDocument onUpload={handleUpload} uploading={uploading} />
      </section>

      <section aria-label="Documents">
        <h2 className="section-title">Documents</h2>

        {documentsLoading && <LoadingState message="Loading documents..." />}
        <ErrorMessage message={documentsError} onRetry={loadDocuments} />

        {!documentsLoading && !documentsError && documents.length === 0 && (
          <p className="muted">No documents yet. Upload a .txt file to get started.</p>
        )}

        <div className="document-list">
          {documents.map((document) => (
            <DocumentCard
              key={document.filename}
              document={document}
              onDelete={handleDelete}
              deleting={deletingFile === document.filename}
            />
          ))}
        </div>
      </section>
    </div>
  );
}

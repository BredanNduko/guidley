import { FileText, Trash2 } from "lucide-react";

export default function DocumentCard({ document, onDelete, deleting }) {
  const chunks = document.chunk_count ?? document.chunks ?? 0;

  return (
    <article className="card document-card">
      <div className="document-info">
        <span className="source-icon" aria-hidden="true">
          <FileText size={16} />
        </span>
        <div>
          <p className="source-filename">{document.filename}</p>
          <p className="source-meta">
            {chunks} {chunks === 1 ? "chunk" : "chunks"}
          </p>
        </div>
      </div>

      <button
        type="button"
        className="button danger"
        onClick={() => onDelete(document.filename)}
        disabled={deleting}
      >
        <Trash2 size={14} aria-hidden="true" />
        {deleting ? "Deleting..." : "Delete"}
      </button>
    </article>
  );
}

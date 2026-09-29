import { ChevronDown, ChevronUp, FileText } from "lucide-react";
import { useState } from "react";

const PREVIEW_LENGTH = 220;

export default function SourceCard({ source }) {
  const [expanded, setExpanded] = useState(false);

  const text = source.text || "";
  const isLong = text.length > PREVIEW_LENGTH;
  const visibleText =
    expanded || !isLong ? text : `${text.slice(0, PREVIEW_LENGTH).trimEnd()}...`;

  return (
    <article className="card source-card">
      <header className="source-header">
        <span className="source-icon" aria-hidden="true">
          <FileText size={16} />
        </span>
        <div>
          <p className="source-filename">{source.filename}</p>
          <p className="source-meta">Section / Chunk {source.chunk_index}</p>
        </div>
      </header>

      <p className="source-text">{visibleText}</p>

      {isLong && (
        <button
          type="button"
          className="button link"
          onClick={() => setExpanded((current) => !current)}
        >
          {expanded ? (
            <>
              Show less <ChevronUp size={14} aria-hidden="true" />
            </>
          ) : (
            <>
              Show more <ChevronDown size={14} aria-hidden="true" />
            </>
          )}
        </button>
      )}
    </article>
  );
}

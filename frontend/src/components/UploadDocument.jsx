import { Upload } from "lucide-react";
import { useRef, useState } from "react";

export default function UploadDocument({ onUpload, uploading }) {
  const inputRef = useRef(null);
  const [filename, setFilename] = useState("");

  async function handleChange(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    setFilename(file.name);
    await onUpload(file);

    // Allow re-uploading a file with the same name.
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <div className="upload-area">
      <input
        ref={inputRef}
        id="document-upload"
        className="visually-hidden"
        type="file"
        accept=".txt"
        onChange={handleChange}
        disabled={uploading}
      />
      <label htmlFor="document-upload" className="upload-label">
        <Upload size={18} aria-hidden="true" />
        <span className="upload-title">
          {uploading ? "Uploading..." : "Upload document"}
        </span>
        <span className="upload-hint">
          {filename ? `Last selected: ${filename}` : "Only .txt files are supported"}
        </span>
      </label>
    </div>
  );
}

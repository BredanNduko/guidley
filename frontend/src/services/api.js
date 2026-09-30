const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const NETWORK_ERROR =
  "Unable to connect to Guidely. Please check that the backend is running.";
const UNAVAILABLE_ERROR =
  "Guidely is temporarily unavailable. Please try again later.";
const GENERIC_ERROR = "Something went wrong. Please try again.";

/**
 * Error type used across the app so components never deal with raw
 * backend payloads or fetch exceptions.
 */
export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function friendlyMessage(status, detail) {
  if (status === 400 || status === 404) {
    return detail || GENERIC_ERROR;
  }

  if (status === 503 || status >= 500) {
    return detail || UNAVAILABLE_ERROR;
  }

  return detail || GENERIC_ERROR;
}

async function readDetail(response) {
  try {
    const body = await response.json();
    return typeof body?.detail === "string" ? body.detail : "";
  } catch {
    return "";
  }
}

async function request(path, options = {}) {
  let response;

  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new ApiError(NETWORK_ERROR, 0);
  }

  if (!response.ok) {
    const detail = await readDetail(response);
    throw new ApiError(friendlyMessage(response.status, detail), response.status);
  }

  return response.json();
}

export function searchQuestion(question) {
  return request("/search/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: question.trim() }),
  });
}

export function getDocuments() {
  return request("/documents/");
}

export function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);

  return request("/documents/", { method: "POST", body: formData });
}

export function deleteDocument(filename) {
  return request(`/documents/${encodeURIComponent(filename)}`, { method: "DELETE" });
}

export function reindexDocuments() {
  return request("/documents/reindex", { method: "POST" });
}

export function getHealth() {
  return request("/health");
}

export function getMetrics() {
  return request("/metrics");
}

export { API_URL };

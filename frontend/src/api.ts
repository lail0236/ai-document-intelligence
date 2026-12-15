import type {
  DocumentItem,
  EmbeddingResponse,
  QuestionAnswer,
  UploadResponse,
} from "./types";

const API_BASE = "/api";

async function readError(response: Response): Promise<string> {
  const body = await response.text();
  const contentType = response.headers.get("content-type") ?? "";

  // Vite's dev proxy reports an upstream connection failure as a plain-text
  // HTTP 500. FastAPI's normal JSON 500 responses remain ordinary server errors.
  if (response.status === 500 && contentType.includes("text/plain")) {
    return "Cannot reach the DocuMind backend. Start the FastAPI server in a separate terminal, then refresh and try again.";
  }

  try {
    const data = body ? JSON.parse(body) : null;
    const detail = data?.detail ?? data?.message;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail.map((item) => item?.msg ?? JSON.stringify(item)).join("; ");
    }
    if (detail !== undefined) return JSON.stringify(detail);
  } catch {
    if (body.trim()) return body.trim();
  }

  return `The server returned an error (${response.status}).`;
}

async function request(url: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(url, init);
  } catch {
    throw new Error(
      "Cannot reach the DocuMind backend. Start the FastAPI server in a separate terminal, then refresh and try again.",
    );
  }
}

export async function getDocuments(): Promise<DocumentItem[]> {
  const response = await request(`${API_BASE}/documents/`);
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function uploadPdf(file: File): Promise<UploadResponse> {
  const body = new FormData();
  body.append("file", file);
  const response = await request(`${API_BASE}/documents/upload`, {
    method: "POST",
    body,
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function generateEmbeddings(documentId: string): Promise<EmbeddingResponse> {
  const response = await request(`${API_BASE}/documents/${documentId}/embeddings`, {
    method: "POST",
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function askQuestion(
  query: string,
  documentId: string,
): Promise<QuestionAnswer> {
  const response = await request(`${API_BASE}/qa/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, document_id: documentId, top_k: 5 }),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function deleteDocument(documentId: string): Promise<void> {
  const response = await request(`${API_BASE}/documents/${documentId}`, {
    method: "DELETE",
  });
  if (!response.ok) throw new Error(await readError(response));
}

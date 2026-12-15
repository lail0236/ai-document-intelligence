import type {
  DocumentItem,
  EmbeddingResponse,
  QuestionAnswer,
  UploadResponse,
} from "./types";

const API_BASE = "/api";

async function readError(response: Response): Promise<string> {
  const body = await response.text();

  // Vite's development proxy returns a plain-text 500 when the FastAPI
  // server is offline. Distinguish that from a genuine backend 500.
  if (
    response.status === 500 &&
    /http proxy error|econnrefused|proxy error|socket hang up/i.test(body)
  ) {
    return "Cannot reach the DocuMind backend. Make sure the FastAPI server is running at http://127.0.0.1:8000, then try again.";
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
      "Cannot reach the DocuMind backend. Make sure the FastAPI server is running at http://127.0.0.1:8000, then try again.",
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

import type {
  DocumentItem,
  EmbeddingResponse,
  QuestionAnswer,
  UploadResponse,
} from "./types";

const API_BASE = "/api";

async function readError(response: Response): Promise<string> {
  try {
    const data = await response.json();
    if (typeof data.detail === "string") return data.detail;
    return JSON.stringify(data.detail ?? data);
  } catch {
    return `Request failed (${response.status})`;
  }
}

export async function getDocuments(): Promise<DocumentItem[]> {
  const response = await fetch(`${API_BASE}/documents/`);
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function uploadPdf(file: File): Promise<UploadResponse> {
  const body = new FormData();
  body.append("file", file);
  const response = await fetch(`${API_BASE}/documents/upload`, {
    method: "POST",
    body,
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function generateEmbeddings(documentId: string): Promise<EmbeddingResponse> {
  const response = await fetch(`${API_BASE}/documents/${documentId}/embeddings`, {
    method: "POST",
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

export async function askQuestion(
  query: string,
  documentId: string,
): Promise<QuestionAnswer> {
  const response = await fetch(`${API_BASE}/qa/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, document_id: documentId, top_k: 5 }),
  });
  if (!response.ok) throw new Error(await readError(response));
  return response.json();
}

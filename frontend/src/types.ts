export interface DocumentItem {
  id: string;
  filename: string;
  page_count: number;
  raw_character_count: number;
  cleaned_character_count: number;
  uploaded_at: string;
}

export interface UploadResponse {
  document_id: string;
  filename: string;
  page_count: number;
  raw_character_count: number;
  cleaned_character_count: number;
  uploaded_at: string;
}

export interface EmbeddingResponse {
  document_id: string;
  chunk_count: number;
  embeddings_created: number;
  model: string;
  message: string;
}

export interface QuestionSource {
  document_id: string;
  filename: string;
  chunk_id: number;
  chunk_index: number;
  similarity_score: number;
  excerpt: string;
}

export interface QuestionAnswer {
  question: string;
  answer: string;
  answer_type: string;
  sources: QuestionSource[];
  message: string;
}

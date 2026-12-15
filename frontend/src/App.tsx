import { useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  ArrowUpRight,
  CheckCircle2,
  FileText,
  Files,
  FileUp,
  LoaderCircle,
  MessageSquareText,
  Plus,
  RefreshCw,
  Search,
  Send,
  Trash2,
  Sparkles,
  X,
} from "lucide-react";
import { askQuestion, deleteDocument, generateEmbeddings, getDocuments, uploadPdf } from "./api";
import type { DocumentItem, QuestionAnswer } from "./types";

function formatDate(value: string) {
  return new Date(value).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

function formatNumber(value: number) {
  return new Intl.NumberFormat().format(value);
}

export default function App() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<QuestionAnswer | null>(null);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [deletingId, setDeletingId] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const fileInput = useRef<HTMLInputElement>(null);

  const selectedDocument = documents.find((doc) => doc.id === selectedId);
  const filteredDocuments = documents.filter((doc) =>
    doc.filename.toLowerCase().includes(searchTerm.toLowerCase()),
  );

  async function refreshDocuments(preferredId?: string) {
    setLoadingDocs(true);
    try {
      const items = await getDocuments();
      setDocuments(items);
      if (preferredId && items.some((item) => item.id === preferredId)) {
        setSelectedId(preferredId);
      } else if (selectedId && items.some((item) => item.id === selectedId)) {
        // Keep current selection.
      } else if (items.length > 0) {
        setSelectedId(items[0].id);
      } else {
        setSelectedId("");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load documents.");
    } finally {
      setLoadingDocs(false);
    }
  }

  useEffect(() => {
    void refreshDocuments();
    // Load the library once when the application opens.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setError("");
    setNotice("");
    setAnswer(null);

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please choose a PDF file.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError("The PDF must be 10 MB or smaller.");
      return;
    }

    setUploading(true);
    try {
      const uploaded = await uploadPdf(file);
      setNotice("PDF uploaded. Preparing it for questions…");
      // New uploads already receive chunks in the backend. Generate local
      // embeddings so the document is immediately ready for RAG questions.
      const embeddingResult = await generateEmbeddings(uploaded.document_id);
      await refreshDocuments(uploaded.document_id);
      setNotice(
        `Ready to ask questions. ${embeddingResult.embeddings_created} document chunks indexed locally.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
      // The upload may have succeeded even if embedding generation failed.
      await refreshDocuments();
    } finally {
      setUploading(false);
    }
  }

  async function handleAsk(event: React.FormEvent) {
    event.preventDefault();
    if (!selectedId || !question.trim()) return;
    setError("");
    setNotice("");
    setAsking(true);
    setAnswer(null);
    try {
      const result = await askQuestion(question.trim(), selectedId);
      setAnswer(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not answer that question.");
    } finally {
      setAsking(false);
    }
  }

  async function handleDeleteDocument(id: string, filename: string) {
    const confirmed = window.confirm(
      `Delete "${filename}" and its indexed content? This cannot be undone.`,
    );
    if (!confirmed) return;

    setDeletingId(id);
    setError("");
    setNotice("");
    if (selectedId === id) setAnswer(null);

    try {
      await deleteDocument(id);
      await refreshDocuments();
      setNotice(`"${filename}" was deleted from your library.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete the document.");
    } finally {
      setDeletingId("");
    }
  }

  function chooseDocument(id: string) {
    setSelectedId(id);
    setAnswer(null);
    setError("");
    setNotice("");
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="DocuMind home">
          <span className="brand-mark"><Sparkles size={19} /></span>
          <span>documind<span className="brand-period">.</span></span>
        </a>
        <div className="topbar-right">
          <span className="local-status"><span className="status-dot" /> Local workspace</span>
          <span className="avatar">DI</span>
        </div>
      </header>

      <main className="workspace">
        <section className="welcome-row">
          <div>
            <div className="eyebrow">DOCUMENT INTELLIGENCE WORKSPACE</div>
            <h1>Your documents,<br className="mobile-break" /> understood.</h1>
            <p className="welcome-copy">
              Upload a PDF, ask a question, and explore answers grounded in your documents.
            </p>
          </div>
          <div className="welcome-art" aria-hidden="true">
            <div className="art-orbit orbit-one" />
            <div className="art-orbit orbit-two" />
            <div className="art-paper"><FileText size={42} strokeWidth={1.35} /></div>
            <div className="art-spark"><Sparkles size={18} /></div>
          </div>
        </section>

        <section className="stats-row" aria-label="Workspace statistics">
          <div className="stat-card">
            <span className="stat-icon purple"><Files size={18} /></span>
            <div><strong>{documents.length}</strong><span>Saved documents</span></div>
          </div>
          <div className="stat-card">
            <span className="stat-icon green"><CheckCircle2 size={18} /></span>
            <div><strong>Local</strong><span>Embedding engine</span></div>
          </div>
          <div className="stat-card">
            <span className="stat-icon amber"><Sparkles size={18} /></span>
            <div><strong>Source-backed</strong><span>Answers with references</span></div>
          </div>
        </section>

        {(error || notice) && (
          <div className={`feedback ${error ? "feedback-error" : "feedback-success"}`} role="status">
            {error ? <AlertCircle size={17} /> : <CheckCircle2 size={17} />}
            <span>{error || notice}</span>
            <button className="feedback-close" onClick={() => { setError(""); setNotice(""); }} aria-label="Dismiss">
              <X size={16} />
            </button>
          </div>
        )}

        <div className="content-grid">
          <aside className="library-panel panel">
            <div className="panel-heading">
              <div>
                <div className="section-kicker">YOUR LIBRARY</div>
                <h2>Documents</h2>
              </div>
              <button className="icon-button" onClick={() => void refreshDocuments()} title="Refresh documents">
                <RefreshCw size={16} />
              </button>
            </div>

            <button className="upload-button" onClick={() => fileInput.current?.click()} disabled={uploading}>
              {uploading ? <LoaderCircle className="spin" size={18} /> : <Plus size={18} />}
              {uploading ? "Processing PDF…" : "Upload a PDF"}
            </button>
            <input
              ref={fileInput}
              className="hidden-input"
              type="file"
              accept="application/pdf,.pdf"
              onChange={handleUpload}
            />
            <p className="upload-hint"><FileUp size={13} /> PDF only · Maximum 10 MB</p>

            <div className="library-search">
              <Search size={15} />
              <input
                value={searchTerm}
                onChange={(event) => setSearchTerm(event.target.value)}
                placeholder="Find a document"
                aria-label="Find a document"
              />
            </div>

            <div className="document-list">
              {loadingDocs ? (
                <div className="empty-state"><LoaderCircle className="spin" size={20} /><span>Loading library…</span></div>
              ) : filteredDocuments.length === 0 ? (
                <div className="empty-state">
                  <Files size={25} />
                  <strong>{documents.length ? "No matches found" : "Your library is empty"}</strong>
                  <span>{documents.length ? "Try another filename." : "Upload a PDF to get started."}</span>
                </div>
              ) : (
                filteredDocuments.map((doc) => (
                  <div className="document-row" key={doc.id}>
                    <button
                      className={`document-item ${selectedId === doc.id ? "selected" : ""}`}
                      onClick={() => chooseDocument(doc.id)}
                    >
                      <span className="document-icon"><FileText size={18} /></span>
                      <span className="document-meta">
                        <strong title={doc.filename}>{doc.filename}</strong>
                        <small>{doc.page_count} pages · {formatDate(doc.uploaded_at)}</small>
                      </span>
                      {selectedId === doc.id && <span className="selected-indicator" />}
                    </button>
                    <button
                      className="delete-document-button"
                      onClick={() => void handleDeleteDocument(doc.id, doc.filename)}
                      disabled={deletingId === doc.id || uploading}
                      aria-label={`Delete ${doc.filename}`}
                      title="Delete document"
                    >
                      {deletingId === doc.id
                        ? <LoaderCircle className="spin" size={15} />
                        : <Trash2 size={15} />}
                    </button>
                  </div>
                ))
              )}
            </div>
            <div className="library-footer">
              <span className="status-dot" /> Stored in your local PostgreSQL database
            </div>
          </aside>

          <section className="assistant-panel panel">
            <div className="assistant-heading">
              <div className="assistant-title-icon"><MessageSquareText size={19} /></div>
              <div>
                <div className="section-kicker">DOCUMENT ASSISTANT</div>
                <h2>Ask your document</h2>
              </div>
              <span className="powered-label"><span className="status-dot" /> Local RAG</span>
            </div>

            {selectedDocument ? (
              <div className="selected-document-banner">
                <span className="banner-file-icon"><FileText size={17} /></span>
                <div>
                  <strong>{selectedDocument.filename}</strong>
                  <span>{selectedDocument.page_count} pages · {formatNumber(selectedDocument.cleaned_character_count)} characters</span>
                </div>
                <CheckCircle2 size={17} className="ready-check" />
              </div>
            ) : (
              <div className="no-document-banner">
                <Files size={20} />
                <span>Select a document from your library or upload a PDF to begin.</span>
              </div>
            )}

            <div className={`conversation-area ${answer ? "has-answer" : ""}`}>
              {!answer && !asking ? (
                <div className="conversation-empty">
                  <div className="empty-orb"><Sparkles size={25} /></div>
                  <h3>What would you like to know?</h3>
                  <p>Select a document and ask a question. Answers are built from relevant passages in your PDF.</p>
                  <div className="suggestion-list">
                    {[
                      "What are the main requirements?",
                      "What files must be submitted?",
                      "Summarize the key instructions.",
                    ].map((suggestion) => (
                      <button
                        key={suggestion}
                        className="suggestion-chip"
                        disabled={!selectedId}
                        onClick={() => setQuestion(suggestion)}
                      >
                        {suggestion}<ArrowUpRight size={14} />
                      </button>
                    ))}
                  </div>
                </div>
              ) : asking ? (
                <div className="loading-answer">
                  <span className="loading-orb"><Sparkles size={20} /></span>
                  <strong>Searching your document…</strong>
                  <span>Retrieving relevant passages and preparing an answer.</span>
                  <LoaderCircle className="spin" size={18} />
                </div>
              ) : answer ? (
                <div className="answer-content">
                  <div className="question-bubble">
                    <span className="question-label">YOUR QUESTION</span>
                    <p>{answer.question}</p>
                  </div>
                  <div className="answer-heading">
                    <span className="answer-spark"><Sparkles size={16} /></span>
                    <strong>Answer</strong>
                    <span className="extractive-tag">Document-grounded</span>
                  </div>
                  <div className="answer-text">{answer.answer}</div>
                  <div className="source-heading">
                    <span>Supporting passages</span>
                    <span className="source-count">{answer.sources.length} sources</span>
                  </div>
                  <div className="source-list">
                    {answer.sources.map((source) => (
                      <details className="source-card" key={`${source.document_id}-${source.chunk_id}`}>
                        <summary>
                          <span className="source-file-icon"><FileText size={15} /></span>
                          <span className="source-name">
                            <strong>{source.filename}</strong>
                            <small>Passage {source.chunk_index + 1} · Match score {source.similarity_score.toFixed(3)}</small>
                          </span>
                          <ArrowUpRight size={15} className="source-open" />
                        </summary>
                        <p>{source.excerpt}</p>
                      </details>
                    ))}
                  </div>
                  <p className="answer-disclaimer">{answer.message}</p>
                </div>
              ) : null}
            </div>

            <form className="question-composer" onSubmit={handleAsk}>
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder={selectedId ? "Ask anything about this document…" : "Select a document to start asking"}
                disabled={!selectedId || asking}
                rows={2}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey) {
                    event.preventDefault();
                    event.currentTarget.form?.requestSubmit();
                  }
                }}
              />
              <div className="composer-bottom">
                <span><Sparkles size={13} /> Answers include source passages</span>
                <button className="send-button" type="submit" disabled={!selectedId || !question.trim() || asking}>
                  {asking ? <LoaderCircle className="spin" size={17} /> : <Send size={16} />}
                  Ask question
                </button>
              </div>
            </form>
            <div className="assistant-footnote">Enter to send · Shift + Enter for a new line</div>
          </section>
        </div>

        <footer className="page-footer">
          <span>DOCUMIND <span className="brand-period">.</span></span>
          <span>Private by design · Local embeddings · No paid AI APIs</span>
        </footer>
      </main>
    </div>
  );
}

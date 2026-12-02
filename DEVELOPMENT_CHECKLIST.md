# Development Checklist: Evidence-Based Research Paper Intelligence Platform

## Phase 1: Foundation
- [x] Initialize project structure (`backend/` and `frontend/`)
- [x] Backend foundation:
  - [x] Logging configuration (console + `backend/logs/app.log`)
  - [x] Storage utilities (atomic JSON writes, process-wide locks, path traversal validation, ID generation)
  - [x] Pydantic models & standard API response envelope (`{ success: bool, data: Any, error: Optional[str] }`)
  - [x] FastAPI app configuration with CORS, error handlers, and `/api/health`
- [x] Frontend foundation:
  - [x] Initialize Vite + React project (JavaScript)
  - [x] Install and configure Tailwind CSS, Lucide React, React Router DOM, Axios, Recharts
  - [x] Setup UI Design System (Colors: Navy `#172554`, Secondary `#2563EB`, Accent `#0D9488`, Slate background `#F8FAFC`)
  - [x] Setup `DashboardLayout` with Sidebar, Navbar, and responsive container
  - [x] Setup API client with Axios (`src/services/api.js`) and toast notification system (`src/hooks/useToast.jsx`)
- [x] Git commit & push Phase 1

## Phase 2: Upload & Processing
- [x] Backend:
  - [x] File validation (magic bytes verification for PDF + extension check + file size check)
  - [x] SHA-256 duplicate detection
  - [x] PyMuPDF text extraction with page numbers & scanned PDF detection
  - [x] NLP preprocessing & text cleaning (hyphenation, header/footer, reference cleanup, spaCy tokenization/lemmatization)
  - [x] Section detection (Abstract, Introduction, Related Work, Methodology, Results, Discussion, Limitations, Conclusion, Future Scope)
  - [x] Metadata extraction heuristics (Title, Authors, Year, Abstract, Keywords, DOI)
  - [x] Sentence-boundary-aware chunking (400-600 words with overlap, page/section tracking)
  - [x] Extractive structured summarizer (Problem, Objective, Method, Dataset, Algorithms, Findings, Limitations, Future Scope)
  - [x] Background processing queue with polling (`GET /api/papers`)
  - [x] Paper file server (`GET /api/papers/{id}/file`)
  - [x] Papers CRUD endpoints (`POST /api/upload`, `GET /api/papers`, `GET /api/papers/{id}`, `DELETE /api/papers/{id}`, `POST /api/papers/{id}/process`)
- [x] Frontend:
  - [x] Drag-and-drop Upload page with validation & status progress
  - [x] Library page with search, year filter, status badge, reprocess & delete
  - [x] Paper Details page with metadata, section viewer, structured summary, and PDF viewer / page links
- [x] Automated tests & verification
- [x] Git commit & push Phase 2

## Phase 3: NLP Engine (Embeddings, FAISS, TF-IDF)
- [x] Backend:
  - [x] Singleton model loaders (SentenceTransformer `all-MiniLM-L6-v2`, spaCy `en_core_web_sm`)
  - [x] FAISS vector index management (stable vector ID mapping, index rebuild from embeddings / re-embed fallback)
  - [x] Chunk embedding pipeline on process
  - [x] Semantic search service (cosine similarity with normalized embeddings)
  - [x] Filters (`paper_ids`, year range, topic)
  - [x] Search endpoint (`POST /api/search`)
- [x] Frontend:
  - [x] Semantic search input & filtering controls
  - [x] Search results display with relevance scores, paper title, page number, and highlight snippets
- [x] Automated tests & verification
- [x] Git commit & push Phase 3

## Phase 4: AI Assistant (Extractive RAG + Optional Gemini)
- [x] Backend:
  - [x] Question answering engine: retrieve top-k chunks, score sentence relevance, extract direct evidence
  - [x] Strict citation formatting (Paper Title, Page, Section, Supporting Quote, Relevance Score)
  - [x] Low-confidence calibrated threshold fallback ("insufficient evidence" notice)
  - [x] Conversation context & follow-up query rewriting
  - [x] Optional Gemini generation fallback (switchable via `GEMINI_API_KEY`, strictly bounded to evidence context)
  - [x] History storage (`data/history.json`)
  - [x] Endpoints (`POST /api/ask`, `GET /api/history`, `DELETE /api/history`)
- [x] Frontend:
  - [x] Assistant chat interface with revisitable conversation history
  - [x] Rich `EvidenceCard` with clickable paper/page citations and in-app PDF traceability
  - [x] Scope selector (all papers vs specific paper subset)
- [x] Automated tests & verification
- [x] Git commit & push Phase 4

## Phase 5: Paper Comparison
- [x] Backend:
  - [x] Paper comparison service (Objective, Problem, Methodology, Algorithms, Datasets, Metrics, Findings, Limitations)
  - [x] Pairwise similarity matrix (embedding cosine similarity + TF-IDF)
  - [x] Common vs different methodology/dataset extraction
  - [x] Numerical metric comparison with "not directly comparable" guard
  - [x] Endpoint (`POST /api/compare`)
- [x] Frontend:
  - [x] Multi-paper selector (2+ papers)
  - [x] Side-by-side comparison matrix table
  - [x] Pairwise similarity matrix & key differences summary
- [x] Automated tests & verification
- [x] Git commit & push Phase 5

## Phase 6: Research Gap Analysis & Visualizations
- [x] Backend:
  - [x] Research gap analysis engine (TF-IDF keyword extraction, spaCy NER, gensim LDA topic modeling, embeddings, limitation clustering)
  - [x] Unexplored intersections (Algorithm x Dataset x Topic) within the analyzed corpus
  - [x] Formatted gap recommendations with strict "potential gap within analyzed collection" wording
  - [x] Dashboard analytics aggregation (`GET /api/dashboard/stats`)
  - [x] Trend visualizations data (methods, datasets, topics, years) & similarity relationship graph
  - [x] Endpoint (`POST /api/gap-analysis`)
- [x] Frontend:
  - [x] Dashboard page with real metrics, recent papers, recent queries, charts (Recharts)
  - [x] Gap Analysis page with gap cards, LDA clusters, underrepresented topics, evidence coverage, and similarity graph
- [x] Automated tests & verification
- [x] Git commit & push Phase 6

## Phase 7: Literature Review Reports, Integration & Polish
- [x] Backend:
  - [x] Report generation service with ReportLab (Structured PDF export with sections, citations, comparison summaries, gap analysis)
  - [x] Report management endpoints (`POST /api/reports/generate`, `GET /api/reports`, `GET /api/reports/{id}`, `GET /api/reports/{id}/file`)
  - [x] System re-index endpoint (`POST /api/system/reindex`)
- [x] Frontend:
  - [x] Reports page with report generator modal, report history list, download PDF action
  - [x] Settings page (system status, index health, re-index all, clear history, model info)
  - [x] Full evidence traceability verification (clicking citation navigates to page in PDF)
- [x] Verification & Documentation:
  - [x] End-to-end testing with sample research papers
  - [x] Comprehensive `README.md` with architecture, setup instructions, API docs
  - [x] `TESTING_NOTES.md` with test cases and verification logs
  - [x] Pytest test suite passing (22/22)
- [x] Final Git commit & push Phase 7

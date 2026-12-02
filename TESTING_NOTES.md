# Testing & Verification Notes

## 1. Automated Test Suite (`pytest`)
Executed command:
```powershell
python -m pytest tests/ -v
```

Result: **22 passed in 31.72s** (0 failures, 0 skipped).

### Test Coverage Breakdown
| Test File | Test Cases | Verified Behavior |
|---|---|---|
| `tests/test_storage.py` | 5 | Filename sanitization, path traversal guard, PDF `%PDF-` magic-bytes & extension validation, atomic JSON write/read, paper CRUD lifecycle |
| `tests/test_pdf_processing.py` | 7 | Hyphenation repair, sentence boundary segmentation (`e.g.` preservation), PyMuPDF page-numbered extraction, metadata heuristics (title, authors, year, DOI, abstract), section detection, overlapping chunking, structured extractive summary, spaCy lemmatization (with/without stopwords), reference bracket cleanup, and scanned-PDF error detection |
| `tests/test_search_and_qa.py` | 4 | Cosine similarity semantic search, year & topic filters, FAISS vector removal on delete, index rebuild from stored embeddings, extractive QA with page/section citations, calibrated "insufficient evidence" threshold fallback, query history persistence, and follow-up query rewriting |
| `tests/test_services.py` | 3 | Multi-paper comparison matrix, hybrid similarity scoring, "not directly comparable" dataset/metric guardrail, gap analysis with strict "potential gap within analyzed collection" wording, unexplored `Algorithm × Dataset` combinations, and ReportLab PDF compilation |
| `tests/test_api_endpoints.py` | 3 | FastAPI REST integration (`GET /api/health`, `GET /api/dashboard/stats`, `POST /api/upload`, `GET /api/papers`, `GET /api/papers/{id}`, `GET /api/papers/{id}/file`, `POST /api/compare`, `POST /api/gap-analysis`, `POST /api/reports/generate`, `GET /api/reports/{id}/file`, `POST /api/search`, `POST /api/ask`, `GET /api/history`, `POST /api/system/reindex`, `DELETE /api/history`, `DELETE /api/papers/{id}`) |

---

## 2. Frontend Build Verification
Executed command:
```powershell
cd frontend
npm run build
```
Result: **Passed** (`vite v8.3.8`, 2611 modules transformed, production bundle emitted cleanly to `frontend/dist/`).

---

## 3. Functional & Architecture Checks
- **No external DB / Docker**: All state persisted locally under `backend/data/` (`papers.json`, `history.json`, `extracted_text/`, `embeddings/`, `indexes/`, `reports/`).
- **Model Singletons**: `all-MiniLM-L6-v2` (SentenceTransformer) and `en_core_web_sm` (spaCy) are loaded once per process via thread-safe singleton getters.
- **Evidence Traceability**: Clicking `Trace p.N` on any `EvidenceCard` navigates to `/papers/{id}?tab=pdf&page=N&quote=...`, displaying the highlighted supporting quote and opening the embedded PDF viewer at `#page=N`.
- **Clean Working State**: Automated tests clean up temporary test papers, vectors, and history records after execution.

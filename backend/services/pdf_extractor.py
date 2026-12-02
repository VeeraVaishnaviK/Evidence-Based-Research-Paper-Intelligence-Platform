import os
import pymupdf as fitz  # PyMuPDF
import logging
from typing import Dict, Any, List, Tuple
from datetime import datetime

from backend.models.schemas import PaperRecord
from backend.utils.storage import (
    get_paper, save_paper, save_extracted_text
)
from backend.services.text_preprocessor import clean_extracted_text
from backend.services.metadata_extractor import extract_metadata_from_pdf
from backend.services.section_detector import detect_sections_from_pages
from backend.services.text_chunker import chunk_paper_sections
from backend.services.summarizer import build_structured_summary

logger = logging.getLogger("evi_re.services.pdf_extractor")

MIN_EXTRACTED_WORDS_THRESHOLD = 50

def extract_pdf_pages_and_text(pdf_path: str) -> Tuple[List[Dict[str, Any]], str]:
    """
    Open PDF with PyMuPDF and extract text per page.
    Preserves page numbers (1-indexed).
    Detects if the PDF is scanned / empty and raises an error.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at {pdf_path}")

    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    if total_pages == 0:
        doc.close()
        raise ValueError("The uploaded PDF has 0 pages.")

    pages_data = []
    total_words = 0
    raw_first_page = ""

    for p_idx in range(total_pages):
        page = doc[p_idx]
        raw_page_text = page.get_text()
        if p_idx == 0:
            raw_first_page = raw_page_text

        cleaned = clean_extracted_text(raw_page_text)
        word_count = len(cleaned.split())
        total_words += word_count

        pages_data.append({
            "page": p_idx + 1,
            "text": cleaned,
            "word_count": word_count
        })

    doc.close()

    # Scanned PDF check: If entire document has fewer than MIN_EXTRACTED_WORDS_THRESHOLD words
    if total_words < MIN_EXTRACTED_WORDS_THRESHOLD:
        raise ValueError("Scanned PDF – OCR required. No selectable text layer found.")

    return pages_data, raw_first_page

def process_paper_pipeline(paper_id: str) -> None:
    """
    Execute end-to-end extraction pipeline for a paper:
    1. Extract pages and clean text (PyMuPDF)
    2. Extract metadata (heuristics)
    3. Detect sections
    4. Chunk text into overlapping passages
    5. Extract structured summary
    6. Generate chunk embeddings and index in FAISS
    7. Save results and update status
    """
    paper = get_paper(paper_id)
    if not paper:
        logger.error(f"Cannot process paper: {paper_id} not found in storage")
        return

    try:
        # Step 1: Processing started
        paper["processing_status"] = "processing"
        paper["progress"] = 10
        paper["processing_error"] = None
        save_paper(paper_id, paper)
        logger.info(f"Processing started for {paper_id} ({paper.get('file_name')})")

        pdf_path = paper.get("file_path")
        doc = fitz.open(pdf_path)

        # Step 2: Extract text per page
        pages_data, raw_page_1 = extract_pdf_pages_and_text(pdf_path)
        save_extracted_text(paper_id, pages_data)
        paper["progress"] = 30
        save_paper(paper_id, paper)

        # Step 3: Metadata extraction
        metadata = extract_metadata_from_pdf(doc, raw_page_1)
        doc.close()

        paper["title"] = metadata.title or paper.get("file_name")
        paper["authors"] = metadata.authors
        paper["publication_year"] = metadata.publication_year
        paper["abstract"] = metadata.abstract
        paper["keywords"] = metadata.keywords
        paper["doi"] = metadata.doi
        paper["progress"] = 50
        save_paper(paper_id, paper)

        # Step 4: Section detection
        sections = detect_sections_from_pages(pages_data)
        paper["sections"] = [s.model_dump() for s in sections]
        paper["progress"] = 65
        save_paper(paper_id, paper)

        # Step 5: Sentence-aware overlapping chunking
        chunks = chunk_paper_sections(paper_id, sections)
        paper["chunks"] = [c.model_dump() for c in chunks]
        paper["chunk_count"] = len(chunks)
        paper["progress"] = 75
        save_paper(paper_id, paper)

        # Step 6: Extractive structured summary
        summary = build_structured_summary(sections)
        paper["summary"] = summary.model_dump()
        paper["progress"] = 85
        save_paper(paper_id, paper)

        # Step 7: Embeddings & FAISS indexing
        try:
            from backend.services.embedding_service import get_vector_store
            vector_store = get_vector_store()
            vector_store.index_paper_chunks(paper_id, chunks)
        except Exception as emb_err:
            logger.warning(f"Embedding index error for {paper_id}: {emb_err}")
            # If embedding service isn't ready or model is still loading, log it

        # Step 8: Complete
        paper["processing_status"] = "completed"
        paper["progress"] = 100
        save_paper(paper_id, paper)
        logger.info(f"Processing successfully completed for {paper_id}")

    except Exception as e:
        logger.exception(f"Processing failed for paper {paper_id}: {e}")
        paper["processing_status"] = "failed"
        paper["processing_error"] = str(e)
        paper["progress"] = 0
        save_paper(paper_id, paper)

def run_paper_pipeline_background(paper_id: str) -> None:
    """Entry point for FastAPI BackgroundTasks."""
    process_paper_pipeline(paper_id)

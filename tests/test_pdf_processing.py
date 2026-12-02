import pytest
from pathlib import Path
import pymupdf as fitz
from backend.services.text_preprocessor import (
    clean_extracted_text, split_into_sentences, tokenize_and_lemmatize, clean_reference_noise
)
from backend.services.pdf_extractor import extract_pdf_pages_and_text
from backend.services.metadata_extractor import extract_metadata_from_pdf
from backend.services.section_detector import detect_sections_from_pages
from backend.services.text_chunker import chunk_paper_sections
from backend.services.summarizer import build_structured_summary

SAMPLE_PDF_PATH = str(Path(__file__).parent / "data" / "sample_paper_1.pdf")

def test_text_preprocessor():
    raw_text = "The trans-\nformer architecture operates on multi-head attention."
    cleaned = clean_extracted_text(raw_text)
    assert "transformer architecture" in cleaned

    sentences = split_into_sentences("We evaluated model on e.g. SQuAD 2.0. The results show 90% F1.")
    assert len(sentences) >= 2
    assert "We evaluated model on e.g. SQuAD 2.0." in sentences[0]

def test_pdf_extraction_and_page_tracking():
    pages_data, raw_page_1 = extract_pdf_pages_and_text(SAMPLE_PDF_PATH)
    assert len(pages_data) >= 3
    assert pages_data[0]["page"] == 1
    assert "Adaptive Transformer" in pages_data[0]["text"]
    assert pages_data[0]["word_count"] > 30

def test_metadata_extraction():
    doc = fitz.open(SAMPLE_PDF_PATH)
    _, raw_page_1 = extract_pdf_pages_and_text(SAMPLE_PDF_PATH)
    meta = extract_metadata_from_pdf(doc, raw_page_1)
    doc.close()

    assert meta.title is not None
    assert "Adaptive Transformer" in meta.title
    assert meta.publication_year == 2024
    assert meta.doi == "10.1109/TKDE.2024.104231"
    assert len(meta.authors) > 0
    assert any("Vaishnavi" in a for a in meta.authors)
    assert meta.abstract is not None
    assert "Evi-Former" in meta.abstract

def test_section_detection():
    pages_data, _ = extract_pdf_pages_and_text(SAMPLE_PDF_PATH)
    sections = detect_sections_from_pages(pages_data)
    section_names = [s.name for s in sections]

    assert "Introduction" in section_names or any("Intro" in s.heading for s in sections)
    assert any("Methodology" in s.name for s in sections)
    assert any("Results" in s.name for s in sections)
    assert any("Limitations" in s.name for s in sections)

def test_chunking_and_structured_summary():
    pages_data, _ = extract_pdf_pages_and_text(SAMPLE_PDF_PATH)
    sections = detect_sections_from_pages(pages_data)
    chunks = chunk_paper_sections("paper_test_01", sections)

    assert len(chunks) > 0
    first_chunk = chunks[0]
    assert first_chunk.paper_id == "paper_test_01"
    assert first_chunk.chunk_id == "paper_test_01_c0"
    assert first_chunk.page_number >= 1

    summary = build_structured_summary(sections)
    assert summary.objective != "Not found"
    assert summary.limitations != "Not found"
    assert "high computational" in summary.limitations.lower() or "latency" in summary.limitations.lower()


def test_lemmatization_and_reference_noise():
    noisy = "Transformers achieved strong results [1, 2, 5] on datasets [3]."
    cleaned = clean_reference_noise(noisy)
    assert "[1, 2, 5]" not in cleaned
    assert "[3]" not in cleaned

    lemmas_with_stop = tokenize_and_lemmatize("The models are running quickly.", remove_stopwords=False)
    assert "the" in lemmas_with_stop
    assert "model" in lemmas_with_stop

    lemmas_no_stop = tokenize_and_lemmatize("The models are running quickly.", remove_stopwords=True)
    assert "the" not in lemmas_no_stop
    assert "model" in lemmas_no_stop


def test_scanned_pdf_detection(tmp_path):
    empty_pdf = tmp_path / "scanned.pdf"
    doc = fitz.open()
    doc.new_page()
    doc.save(str(empty_pdf))
    doc.close()

    with pytest.raises(ValueError, match="Scanned PDF"):
        extract_pdf_pages_and_text(str(empty_pdf))

import re
from typing import Dict, Any, List, Optional
import pymupdf as fitz  # PyMuPDF
from backend.models.schemas import PaperMetadata

DOI_REGEX = re.compile(r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+')
YEAR_TEXT_REGEX = re.compile(r'\b(?:published\s+in|year|proceedings|copyright|©|\(c\)|ieee|acm|arxiv)?\s*(19\d{2}|20\d{2})\b', re.IGNORECASE)
EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
ABSTRACT_START_REGEX = re.compile(r'\b(?:abstract)\b[:\s—\-]*', re.IGNORECASE)
KEYWORDS_START_REGEX = re.compile(r'\b(?:keywords?|index\s+terms?)\b[:\s—\-]*', re.IGNORECASE)

GENERIC_TITLES = {"untitled", "anonymous", "(anonymous)", "report", "paper", "draft", "latex", "microsoft word"}

def extract_metadata_from_pdf(doc: fitz.Document, raw_text_page1: str) -> PaperMetadata:
    """
    Extract paper metadata (Title, Authors, Year, Abstract, Keywords, DOI)
    using first-page visual font layout from PyMuPDF and regex heuristics.
    Never invents data - returns None/empty if not reliably found.
    """
    title: Optional[str] = None
    authors: List[str] = []
    publication_year: Optional[int] = None
    abstract: Optional[str] = None
    keywords: List[str] = []
    doi: Optional[str] = None

    # 1. Document properties check first (excluding generic placeholders)
    doc_meta = doc.metadata or {}
    meta_title = (doc_meta.get("title") or "").strip()
    if meta_title and len(meta_title) > 5 and meta_title.lower() not in GENERIC_TITLES:
        if not re.search(r'^(untitled|microsoft word|latex|paper|draft|\(anonymous\))', meta_title, re.IGNORECASE):
            title = meta_title

    # 2. Page 1 Block & Span analysis for Title and Authors
    if len(doc) > 0:
        page1 = doc[0]
        page_dict = page1.get_text("dict")
        blocks = page_dict.get("blocks", [])

        spans_info = []
        for b in blocks:
            if "lines" in b:
                for line in b["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if text and len(text) > 1:
                            spans_info.append({
                                "text": text,
                                "size": span["size"],
                                "flags": span.get("flags", 0),
                                "bbox": span["bbox"]
                            })

        # Find Title from spans if not found from doc metadata
        if not title and spans_info:
            max_size = max(s["size"] for s in spans_info)
            # Find top spans with font size close to max_size in the upper half of page 1
            title_spans = [
                s for s in spans_info
                if s["size"] >= max_size - 1.5 and s["bbox"][1] < 380
            ]
            if title_spans:
                candidate_title = " ".join(s["text"] for s in title_spans).strip()
                candidate_title = re.sub(r'\s+', ' ', candidate_title)
                if len(candidate_title) > 6 and candidate_title.lower() not in GENERIC_TITLES:
                    title = candidate_title

        # Fallback to first substantive non-journal line from raw text
        if not title:
            lines = [l.strip() for l in raw_text_page1.split("\n") if len(l.strip()) > 6]
            for l in lines[:5]:
                if not re.search(r'^(volume|issue|proceedings|journal|ieee|arxiv|springer|\(anonymous\))', l, re.IGNORECASE):
                    title = l
                    break

        # Authors heuristic: text appearing between title and Abstract
        lines = [l.strip() for l in raw_text_page1.split("\n") if l.strip()]
        author_candidates = []
        in_author_zone = False

        for line in lines:
            if title and (title.lower() in line.lower() or line.lower() in title.lower()):
                in_author_zone = True
                continue
            if in_author_zone:
                if ABSTRACT_START_REGEX.search(line) or re.match(r'^(?:1\.?\s+)?introduction', line, re.IGNORECASE):
                    break
                # Skip institutions, emails, publication venues, DOIs
                if EMAIL_REGEX.search(line) or DOI_REGEX.search(line):
                    continue
                if re.search(r'\b(university|institute|department|dept\.|laboratory|center|college|school|published in|transactions|ieee|acm)\b', line, re.IGNORECASE):
                    continue
                if len(line) < 120 and not re.search(r'^[0-9\s,\-\*]+$', line):
                    parts = re.split(r'[,;]|\band\b', line)
                    for p in parts:
                        p_clean = re.sub(r'[\d\*\†\‡\§]', '', p).strip()
                        words = p_clean.split()
                        if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w and w[0].isalpha()):
                            author_candidates.append(p_clean)

        if author_candidates:
            seen = set()
            authors = [a for a in author_candidates if not (a in seen or seen.add(a))]

    # 3. Abstract Extraction
    full_first_pages = raw_text_page1
    if len(doc) > 1:
        full_first_pages += "\n" + doc[1].get_text()

    abs_match = ABSTRACT_START_REGEX.search(full_first_pages)
    if abs_match:
        start_idx = abs_match.end()
        end_match = re.search(
            r'\b(?:keywords?|index\s+terms?|1\.?\s+introduction|i\.?\s+introduction)\b',
            full_first_pages[start_idx:],
            re.IGNORECASE
        )
        if end_match:
            candidate_abs = full_first_pages[start_idx:start_idx + end_match.start()].strip()
        else:
            candidate_abs = full_first_pages[start_idx:start_idx + 1800].strip()

        candidate_abs = re.sub(r'\s+', ' ', candidate_abs).strip()
        if len(candidate_abs) > 50:
            abstract = candidate_abs

    # 4. Keywords Extraction
    kw_match = KEYWORDS_START_REGEX.search(full_first_pages)
    if kw_match:
        start_kw = kw_match.end()
        kw_text_block = full_first_pages[start_kw:start_kw + 400]
        end_kw = re.search(r'\n{2,}|\b(?:1\.?\s+introduction|i\.?\s+introduction)\b', kw_text_block, re.IGNORECASE)
        if end_kw:
            kw_raw = kw_text_block[:end_kw.start()]
        else:
            kw_raw = kw_text_block.split("\n")[0]

        raw_items = re.split(r'[,;•—\n]', kw_raw)
        for item in raw_items:
            item_clean = item.strip().strip(".")
            if 2 <= len(item_clean) <= 60 and not re.match(r'^(and|or|the)$', item_clean, re.IGNORECASE):
                keywords.append(item_clean)

    # 5. DOI Extraction
    doi_match = DOI_REGEX.search(full_first_pages)
    if doi_match:
        doi = doi_match.group(0).rstrip(".,;")

    # 6. Publication Year Extraction
    # Priority: explicitly stated publication year in text near "Published in", copyright, or DOI line
    text_year_match = re.search(r'\b(?:published\s+in|copyright|©|\(c\)|ieee|acm|arxiv)?\s*(19\d{2}|20\d{2})\b', raw_text_page1, re.IGNORECASE)
    if text_year_match and text_year_match.group(1):
        publication_year = int(text_year_match.group(1))

    # If no explicit year in text, check doc metadata creationDate
    if not publication_year and doc_meta.get("creationDate"):
        m = re.search(r'D:(\d{4})', doc_meta["creationDate"])
        if m:
            yr = int(m.group(1))
            if 1950 <= yr <= 2030:
                publication_year = yr

    return PaperMetadata(
        title=title,
        authors=authors,
        publication_year=publication_year,
        abstract=abstract,
        keywords=keywords,
        doi=doi
    )

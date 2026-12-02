import os
import json
import logging
import threading
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np

logger = logging.getLogger("evi_re.storage")

# Thread lock for file operations
_LOCK = threading.RLock()

# Base paths
BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_DIR / "data"
UPLOADS_DIR = BACKEND_DIR / "uploads"
EXTRACTED_TEXT_DIR = DATA_DIR / "extracted_text"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
INDEXES_DIR = DATA_DIR / "indexes"
REPORTS_DIR = DATA_DIR / "reports"

PAPERS_FILE = DATA_DIR / "papers.json"
HISTORY_FILE = DATA_DIR / "history.json"

# Ensure directories exist
for d in [DATA_DIR, UPLOADS_DIR, EXTRACTED_TEXT_DIR, EMBEDDINGS_DIR, INDEXES_DIR, REPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

def atomic_write_json(file_path: Path, data: Any) -> None:
    """Safely write JSON using a temporary file and atomic replace."""
    with _LOCK:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        dir_name = file_path.parent
        with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, encoding="utf-8") as tf:
            json.dump(data, tf, indent=2, ensure_ascii=False)
            tf.flush()
            os.fsync(tf.fileno())
            temp_name = tf.name
        os.replace(temp_name, file_path)

def read_json(file_path: Path, default: Any = None) -> Any:
    """Read JSON file with process lock. Return default if file does not exist."""
    with _LOCK:
        if not file_path.exists():
            return default if default is not None else {}
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading JSON from {file_path}: {e}")
            return default if default is not None else {}

# Papers Storage Management
def get_all_papers() -> Dict[str, Any]:
    """Retrieve all papers dictionary keyed by paper_id."""
    return read_json(PAPERS_FILE, default={})

def get_paper(paper_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a single paper by ID."""
    papers = get_all_papers()
    return papers.get(paper_id)

def save_paper(paper_id: str, paper_data: Dict[str, Any]) -> None:
    """Create or update a paper record."""
    with _LOCK:
        papers = get_all_papers()
        papers[paper_id] = paper_data
        atomic_write_json(PAPERS_FILE, papers)
        logger.info(f"Saved paper record for {paper_id}")

def delete_paper_record(paper_id: str) -> bool:
    """Delete a paper record and its associated text, embeddings, and PDF."""
    with _LOCK:
        papers = get_all_papers()
        if paper_id not in papers:
            return False
        
        record = papers.pop(paper_id)
        atomic_write_json(PAPERS_FILE, papers)

        # Clean up files
        pdf_path = record.get("file_path")
        if pdf_path and os.path.exists(pdf_path):
            try:
                os.remove(pdf_path)
            except Exception as e:
                logger.warning(f"Could not remove PDF file {pdf_path}: {e}")

        text_file = EXTRACTED_TEXT_DIR / f"{paper_id}.json"
        if text_file.exists():
            try:
                text_file.unlink()
            except Exception as e:
                logger.warning(f"Could not remove extracted text file {text_file}: {e}")

        emb_file = EMBEDDINGS_DIR / f"{paper_id}.npy"
        if emb_file.exists():
            try:
                emb_file.unlink()
            except Exception as e:
                logger.warning(f"Could not remove embeddings file {emb_file}: {e}")

        return True

# Large Extracted Text Storage
def save_extracted_text(paper_id: str, pages_data: List[Dict[str, Any]]) -> None:
    """Store large page-by-page text content separately."""
    file_path = EXTRACTED_TEXT_DIR / f"{paper_id}.json"
    atomic_write_json(file_path, pages_data)

def get_extracted_text(paper_id: str) -> List[Dict[str, Any]]:
    """Load large page-by-page text content."""
    file_path = EXTRACTED_TEXT_DIR / f"{paper_id}.json"
    return read_json(file_path, default=[])

# Embeddings Storage
def save_embeddings(paper_id: str, embeddings: np.ndarray) -> None:
    """Store embeddings array for a paper."""
    with _LOCK:
        file_path = EMBEDDINGS_DIR / f"{paper_id}.npy"
        np.save(str(file_path), embeddings)

def get_embeddings(paper_id: str) -> Optional[np.ndarray]:
    """Retrieve embeddings array for a paper."""
    with _LOCK:
        file_path = EMBEDDINGS_DIR / f"{paper_id}.npy"
        if file_path.exists():
            try:
                return np.load(str(file_path))
            except Exception as e:
                logger.error(f"Error loading embeddings for {paper_id}: {e}")
        return None

# QA & Search History Storage
def get_history() -> List[Dict[str, Any]]:
    """Retrieve query/QA history."""
    return read_json(HISTORY_FILE, default=[])

def append_history_item(item: Dict[str, Any]) -> None:
    """Append a search/question record to history."""
    with _LOCK:
        history = get_history()
        history.insert(0, item)  # Latest first
        # Keep latest 200 items
        history = history[:200]
        atomic_write_json(HISTORY_FILE, history)


def clear_history() -> None:
    """Clear all saved search and QA history."""
    with _LOCK:
        atomic_write_json(HISTORY_FILE, [])

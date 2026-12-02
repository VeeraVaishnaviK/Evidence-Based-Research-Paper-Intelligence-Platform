import os
import hashlib
import uuid
import re
from pathlib import Path
from typing import Tuple

# PDF Magic Bytes: %PDF-
PDF_MAGIC_BYTES = b"%PDF-"

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent directory traversal and remove illegal chars."""
    basename = os.path.basename(filename)
    # Remove any non-alphanumeric, dot, underscore, or dash
    cleaned = re.sub(r'[^a-zA-Z0-9._-]', '_', basename)
    return cleaned or "unnamed_paper.pdf"

def generate_paper_id() -> str:
    """Generate a clean, collision-free paper ID."""
    return f"paper_{uuid.uuid4().hex[:12]}"

def validate_pdf_content(file_bytes: bytes, filename: str) -> Tuple[bool, str]:
    """
    Validate that the file has a .pdf extension, valid magic bytes,
    and non-empty content.
    """
    if not filename.lower().endswith(".pdf"):
        return False, "File must have a .pdf extension"
    
    if len(file_bytes) < 5:
        return False, "File is empty or corrupted"
        
    if not file_bytes.startswith(PDF_MAGIC_BYTES):
        return False, "Invalid file format: PDF header (%PDF-) not found in magic bytes"
        
    return True, ""

def compute_sha256(file_bytes: bytes) -> str:
    """Compute SHA-256 hash of file bytes for duplicate detection."""
    return hashlib.sha256(file_bytes).hexdigest()

def is_safe_path(base_dir: Path, target_path: Path) -> bool:
    """Ensure target path is strictly within base directory (prevents path traversal)."""
    try:
        resolved_base = base_dir.resolve()
        resolved_target = target_path.resolve()
        return resolved_target.is_relative_to(resolved_base)
    except Exception:
        return False

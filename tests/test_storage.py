import pytest
from pathlib import Path
from backend.utils.file_handler import (
    validate_pdf_content, sanitize_filename, compute_sha256, is_safe_path
)
from backend.utils.storage import (
    atomic_write_json, read_json, save_paper, get_paper, delete_paper_record
)

def test_filename_sanitization():
    assert sanitize_filename("../../malicious/path.pdf") == "path.pdf"
    assert sanitize_filename("safe_paper_1.pdf") == "safe_paper_1.pdf"
    assert sanitize_filename("weird name?*<>|.pdf") == "weird_name_____.pdf"

def test_safe_path():
    base = Path("backend/uploads").resolve()
    target = (base / "valid.pdf").resolve()
    assert is_safe_path(base, target) is True

    unsafe_target = (base / "../../windows/system32").resolve()
    assert is_safe_path(base, unsafe_target) is False

def test_pdf_magic_bytes_validation():
    valid_pdf_bytes = b"%PDF-1.4 sample content with valid header"
    is_valid, err = validate_pdf_content(valid_pdf_bytes, "test.pdf")
    assert is_valid is True
    assert err == ""

    # Wrong extension
    is_valid, err = validate_pdf_content(valid_pdf_bytes, "test.exe")
    assert is_valid is False
    assert "extension" in err

    # Wrong magic bytes
    fake_bytes = b"NOT_A_PDF header content"
    is_valid, err = validate_pdf_content(fake_bytes, "test.pdf")
    assert is_valid is False
    assert "magic bytes" in err

def test_atomic_json_storage(tmp_path):
    test_file = tmp_path / "test_data.json"
    data = {"project": "Evi-RE", "status": "active", "count": 42}
    
    atomic_write_json(test_file, data)
    assert test_file.exists()

    loaded = read_json(test_file)
    assert loaded["project"] == "Evi-RE"
    assert loaded["count"] == 42

def test_paper_crud_storage():
    test_id = "paper_unit_test_001"
    paper_data = {
        "paper_id": test_id,
        "title": "Unit Test Paper",
        "processing_status": "queued",
        "progress": 0,
        "chunks": []
    }
    save_paper(test_id, paper_data)
    loaded = get_paper(test_id)
    assert loaded is not None
    assert loaded["title"] == "Unit Test Paper"

    # Delete
    deleted = delete_paper_record(test_id)
    assert deleted is True
    assert get_paper(test_id) is None

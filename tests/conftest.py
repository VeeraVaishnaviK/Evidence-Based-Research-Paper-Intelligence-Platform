import pytest
from pathlib import Path
from tests.generate_test_paper import create_sample_academic_pdf
from tests.generate_test_paper_2 import create_sample_academic_pdf_2


@pytest.fixture(scope="session", autouse=True)
def ensure_sample_pdfs():
    """Ensure sample academic PDFs exist before running tests."""
    data_dir = Path(__file__).parent / "data"
    p1 = data_dir / "sample_paper_1.pdf"
    p2 = data_dir / "sample_paper_2.pdf"
    if not p1.exists():
        create_sample_academic_pdf(str(p1))
    if not p2.exists():
        create_sample_academic_pdf_2(str(p2))

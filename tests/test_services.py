import os
import pytest
from pathlib import Path
from backend.models.schemas import (
    PaperRecord, PaperSection, StructuredSummary, ChunkMetadata,
    CompareRequest, GapAnalysisRequest, GenerateReportRequest
)
from backend.utils.storage import save_paper, delete_paper_record, get_all_papers
from backend.services.paper_comparator import compare_selected_papers
from backend.services.gap_analyzer import analyze_research_gaps
from backend.services.report_generator import generate_pdf_report, get_all_reports

@pytest.fixture(autouse=True)
def setup_test_papers(tmp_path):
    dummy_pdf_1 = tmp_path / "dummy_1.pdf"
    dummy_pdf_2 = tmp_path / "dummy_2.pdf"
    dummy_pdf_1.write_bytes(b"%PDF-1.4 dummy 1")
    dummy_pdf_2.write_bytes(b"%PDF-1.4 dummy 2")

    # Paper 1
    p1 = PaperRecord(
        paper_id="paper_test_dense_rag",
        title="Adaptive Transformer Architectures for Multimodal Semantic Retrieval",
        authors=["Veera K. Vaishnavi", "Alexander Chen"],
        publication_year=2024,
        abstract="We propose Evi-Former for dense passage retrieval.",
        keywords=["Transformer", "Dense Retrieval", "NLP"],
        doi="10.1109/TKDE.2024.104231",
        file_path=str(dummy_pdf_1),
        file_name="sample_paper_1.pdf",
        file_size=10240,
        sha256="abc111",
        processing_status="completed",
        chunk_count=2,
        summary=StructuredSummary(
            research_problem="Dense technical jargon retrieval challenges.",
            objective="Formulate robust sentence-bounded embedding framework.",
            methodology="12-layer transformer backbone with flash-attention.",
            dataset="SQuAD 2.0, MS-MARCO",
            algorithms="Transformer, BERT, Attention Mechanism",
            main_findings="Outperforms baseline bi-encoder by 3.6% precision.",
            limitations="Requires high computational complexity and latency on low-resource machines.",
            future_scope="Extend architecture with quantized 4-bit weights."
        ),
        sections=[
            PaperSection(name="Abstract", heading="ABSTRACT", start_page=1, end_page=1, text="Abstract text"),
            PaperSection(name="Methodology", heading="METHODOLOGY", start_page=2, end_page=3, text="Methodology text")
        ],
        uploaded_at="2026-11-23T08:00:00"
    )

    # Paper 2
    p2 = PaperRecord(
        paper_id="paper_test_bio_gcn",
        title="Graph Convolutional Networks for Biomedical Knowledge Discovery",
        authors=["Marcus Vance", "Priya Sharma"],
        publication_year=2023,
        abstract="We propose Bio-GCN for relational link prediction.",
        keywords=["Graph Neural Networks", "Knowledge Discovery", "Biomedical"],
        doi="10.1145/3534678.353912",
        file_path=str(dummy_pdf_2),
        file_name="sample_paper_2.pdf",
        file_size=10240,
        sha256="def222",
        processing_status="completed",
        chunk_count=2,
        summary=StructuredSummary(
            research_problem="Inductive link prediction on sparse networks.",
            objective="Develop relational message-passing framework.",
            methodology="Relational graph convolutions parameterized by transformation matrices.",
            dataset="PubMed, Cora",
            algorithms="Graph Convolutional Network, GCN, Adam",
            main_findings="Bio-GCN achieved ROC-AUC of 92.5%, surpassing GAT by 2.4%.",
            limitations="Requires high computational overhead as neighborhood expansion scales exponentially.",
            future_scope="Implement sub-graph sampling to mitigate memory constraints."
        ),
        sections=[
            PaperSection(name="Abstract", heading="ABSTRACT", start_page=1, end_page=1, text="Abstract text"),
            PaperSection(name="Methodology", heading="METHODOLOGY", start_page=2, end_page=3, text="Methodology text")
        ],
        uploaded_at="2026-11-23T08:05:00"
    )

    save_paper(p1.paper_id, p1.model_dump())
    save_paper(p2.paper_id, p2.model_dump())

    yield

    # Teardown
    delete_paper_record(p1.paper_id)
    delete_paper_record(p2.paper_id)

def test_paper_comparison_service():
    req = CompareRequest(paper_ids=["paper_test_dense_rag", "paper_test_bio_gcn"])
    comp = compare_selected_papers(req)

    assert len(comp.papers) == 2
    assert comp.similarity_matrix is not None
    assert comp.similarity_matrix["paper_test_dense_rag"]["paper_test_bio_gcn"] > 0.0

    # Verify metrics guardrail: SQuAD vs PubMed -> not directly comparable
    assert comp.metrics_comparable is False
    assert "different datasets" in comp.metrics_comparison_notes.lower()
    assert comp.key_differences_summary != ""

def test_gap_analysis_service():
    req = GapAnalysisRequest(paper_ids=["paper_test_dense_rag", "paper_test_bio_gcn"])
    gap_res = analyze_research_gaps(req)

    assert gap_res.total_papers_analyzed >= 2
    assert len(gap_res.gaps) > 0

    # Verify wording rule strictly preserved
    first_gap = gap_res.gaps[0]
    assert "potential gap within analyzed collection" in first_gap.title.lower() or "potential gap" in first_gap.description.lower()
    assert first_gap.evidence_coverage in ["High", "Moderate", "Emerging"]
    assert len(first_gap.supporting_papers) > 0
    assert len(gap_res.unexplored_combinations) > 0

def test_report_generation_service():
    req = GenerateReportRequest(
        title="Test Literature Review Report",
        paper_ids=["paper_test_dense_rag", "paper_test_bio_gcn"],
        include_comparisons=True,
        include_gaps=True
    )
    report = generate_pdf_report(req)

    assert report.report_id.startswith("report_")
    assert Path(report.file_path).exists()
    assert report.file_size > 1000  # Valid non-empty PDF
    assert report.paper_count == 2

    # Check report listing
    all_reports = get_all_reports()
    assert any(r.report_id == report.report_id for r in all_reports)

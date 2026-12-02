import os
import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)

from backend.models.schemas import GenerateReportRequest, ReportRecord
from backend.utils.storage import (
    REPORTS_DIR, get_all_papers, atomic_write_json, read_json
)
from backend.services.paper_comparator import compare_selected_papers, CompareRequest
from backend.services.gap_analyzer import analyze_research_gaps, GapAnalysisRequest

logger = logging.getLogger("evi_re.services.reports")
REPORTS_INDEX_FILE = REPORTS_DIR / "reports_index.json"

def generate_pdf_report(request: GenerateReportRequest) -> ReportRecord:
    """
    Generate a professional literature review report using ReportLab.
    Produces an academic PDF complete with paper summaries, comparison matrices,
    and gap analysis.
    """
    report_id = f"report_{uuid.uuid4().hex[:10]}"
    pdf_filename = f"{report_id}.pdf"
    pdf_path = REPORTS_DIR / pdf_filename

    papers_dict = get_all_papers()
    target_pids = request.paper_ids if request.paper_ids else list(papers_dict.keys())
    
    # Filter completed papers
    papers = [
        papers_dict[pid] for pid in target_pids
        if pid in papers_dict and papers_dict[pid].get("processing_status") == "completed"
    ]

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#172554")
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#64748B")
    )
    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#172554"),
        spaceAfter=8,
        spaceBefore=14
    )
    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#2563EB"),
        spaceAfter=4,
        spaceBefore=8
    )
    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#1E293B")
    )
    italic_style = ParagraphStyle(
        "Italic_Custom",
        parent=body_style,
        fontName="Helvetica-Oblique",
        textColor=colors.HexColor("#64748B")
    )

    story = []

    # Title & Header
    story.append(Paragraph(request.title or "Literature Review Synthesis Report", title_style))
    created_str = datetime.utcnow().strftime("%B %d, %Y - %H:%M UTC")
    story.append(Paragraph(f"Synthesized by Evi-RE Intelligence Platform • Corpus Scope: {len(papers)} Papers • Generated: {created_str}", subtitle_style))
    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#172554"), spaceAfter=15))

    # Executive Summary Section
    story.append(Paragraph("1. Executive Corpus Overview", h1_style))
    overview_text = (
        f"This literature review report synthesizes empirical findings, methodological architectures, and research "
        f"trajectories across {len(papers)} peer-reviewed research papers locally indexed in the knowledge base. "
        f"Each section highlights direct extracted evidence without generative hallucination."
    )
    story.append(Paragraph(overview_text, body_style))
    story.append(Spacer(1, 10))

    # Ingested Papers Catalog Table
    table_data = [
        [
            Paragraph("<b>Paper Title</b>", body_style),
            Paragraph("<b>Year</b>", body_style),
            Paragraph("<b>Authors</b>", body_style),
            Paragraph("<b>Chunks</b>", body_style)
        ]
    ]
    for p in papers:
        t = p.get("title") or p.get("file_name", "Unknown")
        y = str(p.get("publication_year") or "N/A")
        auths = ", ".join(p.get("authors", [])[:2]) or "Unspecified"
        chunks = str(p.get("chunk_count") or 0)
        table_data.append([
            Paragraph(t, body_style),
            Paragraph(y, body_style),
            Paragraph(auths, body_style),
            Paragraph(chunks, body_style)
        ])

    t_catalog = Table(table_data, colWidths=[260, 45, 175, 50])
    t_catalog.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
    ]))
    story.append(t_catalog)
    story.append(Spacer(1, 15))

    # Individual Paper Deep-Dives
    story.append(Paragraph("2. Individual Paper Deep-Dives", h1_style))
    for idx, p in enumerate(papers):
        p_title = p.get("title") or p.get("file_name")
        story.append(Paragraph(f"2.{idx+1} {p_title}", h2_style))
        
        sum_data = p.get("summary") or {}
        problem = sum_data.get("research_problem", "Not found")
        obj = sum_data.get("objective", "Not found")
        method = sum_data.get("methodology", "Not found")
        findings = sum_data.get("main_findings", "Not found")
        limits = sum_data.get("limitations", "Not found")

        paper_details = [
            [Paragraph("<b>Problem:</b>", body_style), Paragraph(problem, body_style)],
            [Paragraph("<b>Objective:</b>", body_style), Paragraph(obj, body_style)],
            [Paragraph("<b>Method:</b>", body_style), Paragraph(method, body_style)],
            [Paragraph("<b>Findings:</b>", body_style), Paragraph(findings, body_style)],
            [Paragraph("<b>Limitations:</b>", body_style), Paragraph(limits, body_style)],
        ]
        t_paper = Table(paper_details, colWidths=[80, 450])
        t_paper.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.HexColor("#E2E8F0")),
        ]))
        story.append(t_paper)
        story.append(Spacer(1, 10))

    # Comparative Analysis Section (if enabled)
    if request.include_comparisons and len(papers) >= 2:
        story.append(PageBreak())
        story.append(Paragraph("3. Cross-Paper Comparative Analysis", h1_style))
        try:
            comp_res = compare_selected_papers(CompareRequest(paper_ids=[p["paper_id"] for p in papers[:4]]))
            story.append(Paragraph(f"<b>Key Differences:</b> {comp_res.key_differences_summary}", body_style))
            story.append(Spacer(1, 8))

            comp_table_data = [
                [
                    Paragraph("<b>Dimension</b>", body_style),
                    Paragraph("<b>Shared Across Papers</b>", body_style),
                    Paragraph("<b>Diverging Components</b>", body_style)
                ],
                [
                    Paragraph("<b>Methodologies</b>", body_style),
                    Paragraph(", ".join(comp_res.common_methodologies) if comp_res.common_methodologies else "None identical", body_style),
                    Paragraph(", ".join(comp_res.differing_methodologies[:4]) if comp_res.differing_methodologies else "None", body_style)
                ],
                [
                    Paragraph("<b>Datasets</b>", body_style),
                    Paragraph(", ".join(comp_res.common_datasets) if comp_res.common_datasets else "None shared", body_style),
                    Paragraph(", ".join(comp_res.differing_datasets[:4]) if comp_res.differing_datasets else "None", body_style)
                ]
            ]
            t_comp = Table(comp_table_data, colWidths=[100, 215, 215])
            t_comp.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(t_comp)
            story.append(Spacer(1, 10))
            story.append(Paragraph(f"<i>Metrics Note: {comp_res.metrics_comparison_notes}</i>", italic_style))
        except Exception as e:
            logger.warning(f"Error appending comparison to report: {e}")

    # Research Gaps Section (if enabled)
    if request.include_gaps and len(papers) > 0:
        story.append(Spacer(1, 15))
        story.append(Paragraph("4. Synthesized Research Gaps & Future Directions", h1_style))
        story.append(Paragraph("<i>Note: All findings represent potential gaps within the analyzed collection.</i>", italic_style))
        story.append(Spacer(1, 6))

        try:
            gap_res = analyze_research_gaps(GapAnalysisRequest(paper_ids=[p["paper_id"] for p in papers]))
            for g_idx, gap in enumerate(gap_res.gaps[:4]):
                story.append(Paragraph(f"<b>Gap {g_idx+1}: {gap.title}</b>", h2_style))
                story.append(Paragraph(gap.description, body_style))
                story.append(Paragraph(f"<b>Suggested Direction:</b> {gap.suggested_direction}", body_style))
                story.append(Spacer(1, 6))
        except Exception as e:
            logger.warning(f"Error appending gap analysis to report: {e}")

    # Build PDF
    doc.build(story)
    file_size = os.path.getsize(str(pdf_path))

    record = ReportRecord(
        report_id=report_id,
        title=request.title or "Literature Review Report",
        created_at=datetime.utcnow().isoformat(),
        paper_count=len(papers),
        file_path=str(pdf_path),
        file_name=pdf_filename,
        file_size=file_size
    )

    # Save to reports index
    reports_list = read_json(REPORTS_INDEX_FILE, default=[])
    reports_list.insert(0, record.model_dump())
    atomic_write_json(REPORTS_INDEX_FILE, reports_list)

    logger.info(f"Report generated successfully: {report_id} ({file_size} bytes)")
    return record

def get_all_reports() -> List[ReportRecord]:
    """Retrieve list of generated reports."""
    reports_list = read_json(REPORTS_INDEX_FILE, default=[])
    return [ReportRecord(**r) for r in reports_list]

def get_report_by_id(report_id: str) -> Optional[ReportRecord]:
    """Get single report metadata by ID."""
    reports = get_all_reports()
    for r in reports:
        if r.report_id == report_id:
            return r
    return None

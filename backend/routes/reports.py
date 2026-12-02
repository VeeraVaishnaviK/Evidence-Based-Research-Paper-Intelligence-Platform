import os
import logging
from typing import List
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend.models.schemas import APIResponse, GenerateReportRequest, ReportRecord
from backend.services.report_generator import (
    generate_pdf_report, get_all_reports, get_report_by_id
)

logger = logging.getLogger("evi_re.routes.reports")
router = APIRouter()

@router.post("/reports/generate", response_model=APIResponse[ReportRecord])
async def generate_report_endpoint(request: GenerateReportRequest):
    """Generate a structured PDF literature review report."""
    try:
        report = generate_pdf_report(request)
        return APIResponse(success=True, data=report, error=None)
    except Exception as e:
        logger.exception(f"Report generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reports", response_model=APIResponse[List[ReportRecord]])
async def list_reports_endpoint():
    """Retrieve all generated literature review reports."""
    try:
        reports = get_all_reports()
        return APIResponse(success=True, data=reports, error=None)
    except Exception as e:
        logger.exception(f"Error listing reports: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reports/{report_id}", response_model=APIResponse[ReportRecord])
async def get_report_endpoint(report_id: str):
    """Get metadata for a specific report."""
    report = get_report_by_id(report_id)
    if not report:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    return APIResponse(success=True, data=report, error=None)

@router.get("/reports/{report_id}/file")
async def download_report_pdf(report_id: str):
    """Download the generated report PDF file."""
    report = get_report_by_id(report_id)
    if not report:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")

    file_path = report.file_path
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report PDF file not found on disk")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=f"{report.title.replace(' ', '_')}.pdf"
    )

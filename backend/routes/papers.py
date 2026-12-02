import os
import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse

from backend.models.schemas import APIResponse, PaperRecord, StructuredSummary
from backend.utils.storage import (
    get_all_papers, get_paper, delete_paper_record, save_paper
)

logger = logging.getLogger("evi_re.routes.papers")
router = APIRouter()

@router.get("/papers", response_model=APIResponse[List[PaperRecord]])
async def list_papers(
    q: Optional[str] = Query(None, description="Search query for title, authors or keywords"),
    year: Optional[int] = Query(None, description="Filter by publication year"),
    status: Optional[str] = Query(None, description="Filter by processing status")
):
    """List all papers with optional search and filtering."""
    papers_dict = get_all_papers()
    papers = list(papers_dict.values())

    # Sort descending by upload date
    papers.sort(key=lambda p: p.get("uploaded_at", ""), reverse=True)

    filtered = []
    for p in papers:
        if status and p.get("processing_status") != status:
            continue
        if year and p.get("publication_year") != year:
            continue
        if q:
            q_lower = q.lower()
            title = (p.get("title") or p.get("file_name", "")).lower()
            authors = " ".join(p.get("authors", [])).lower()
            keywords = " ".join(p.get("keywords", [])).lower()
            if q_lower not in title and q_lower not in authors and q_lower not in keywords:
                continue
        filtered.append(PaperRecord(**p))

    return APIResponse(success=True, data=filtered, error=None)

@router.get("/papers/{paper_id}", response_model=APIResponse[PaperRecord])
async def get_paper_details(paper_id: str):
    """Get single paper record by ID."""
    paper = get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Paper {paper_id} not found")
    return APIResponse(success=True, data=PaperRecord(**paper), error=None)

@router.delete("/papers/{paper_id}", response_model=APIResponse[dict])
async def delete_paper(paper_id: str):
    """Delete a paper and clean up its vectors from the FAISS index."""
    paper = get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Paper {paper_id} not found")

    # Remove from FAISS vector index
    try:
        from backend.services.embedding_service import get_vector_store
        vector_store = get_vector_store()
        vector_store.remove_paper_vectors(paper_id)
    except Exception as e:
        logger.warning(f"Error removing vectors for {paper_id}: {e}")

    # Remove paper record and storage files
    deleted = delete_paper_record(paper_id)
    if not deleted:
        raise HTTPException(status_code=500, detail="Failed to delete paper files")

    return APIResponse(success=True, data={"paper_id": paper_id, "deleted": True}, error=None)

@router.post("/papers/{paper_id}/process", response_model=APIResponse[PaperRecord])
async def reprocess_paper(paper_id: str, background_tasks: BackgroundTasks):
    """Trigger reprocessing of a paper."""
    paper = get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Paper {paper_id} not found")

    paper["processing_status"] = "queued"
    paper["progress"] = 0
    paper["processing_error"] = None
    save_paper(paper_id, paper)

    from backend.services.pdf_extractor import run_paper_pipeline_background
    background_tasks.add_task(run_paper_pipeline_background, paper_id)

    return APIResponse(success=True, data=PaperRecord(**paper), error=None)

@router.get("/papers/{paper_id}/summary", response_model=APIResponse[StructuredSummary])
async def get_paper_summary(paper_id: str):
    """Get the structured extractive summary for a paper."""
    paper = get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Paper {paper_id} not found")
    
    summary_data = paper.get("summary")
    if not summary_data:
        raise HTTPException(status_code=404, detail="Summary not available yet for this paper")

    return APIResponse(success=True, data=StructuredSummary(**summary_data), error=None)

@router.get("/papers/{paper_id}/file")
async def get_paper_pdf(paper_id: str):
    """Serve the original PDF file for evidence traceability and in-browser reading."""
    paper = get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Paper {paper_id} not found")

    file_path = paper.get("file_path")
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="PDF file not found on disk")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=paper.get("file_name", "paper.pdf")
    )

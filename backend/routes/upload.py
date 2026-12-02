import logging
import asyncio
from typing import List
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException

from backend.models.schemas import APIResponse, PaperRecord
from backend.utils.file_handler import (
    validate_pdf_content, sanitize_filename, generate_paper_id,
    compute_sha256, is_safe_path
)
from backend.utils.storage import (
    UPLOADS_DIR, get_all_papers, save_paper
)

logger = logging.getLogger("evi_re.routes.upload")
router = APIRouter()

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB limit

@router.post("/upload", response_model=APIResponse[List[PaperRecord]])
async def upload_papers(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...)
):
    """
    Handle single or multi-file PDF uploads.
    Validates magic bytes, extension, file size, detects duplicates,
    saves file and queues background NLP extraction.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    existing_papers = get_all_papers()
    existing_hashes = {
        p.get("sha256"): p for p in existing_papers.values() if p.get("sha256")
    }

    uploaded_records = []
    
    for upload in files:
        filename = sanitize_filename(upload.filename or "paper.pdf")
        content = await upload.read()

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File {filename} exceeds 50MB limit ({len(content)} bytes)"
            )

        # Validate magic bytes and extension
        is_valid, err_msg = validate_pdf_content(content, filename)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"File {filename}: {err_msg}")

        # Duplicate check via SHA-256
        file_hash = compute_sha256(content)
        if file_hash in existing_hashes:
            dup = existing_hashes[file_hash]
            logger.info(f"Duplicate detected for {filename}, matched {dup.get('paper_id')}")
            uploaded_records.append(PaperRecord(**dup))
            continue

        # Save to disk
        paper_id = generate_paper_id()
        saved_name = f"{paper_id}_{filename}"
        dest_path = UPLOADS_DIR / saved_name

        if not is_safe_path(UPLOADS_DIR, dest_path):
            raise HTTPException(status_code=400, detail="Invalid destination path")

        with open(dest_path, "wb") as f:
            f.write(content)

        record = PaperRecord(
            paper_id=paper_id,
            title=None,
            authors=[],
            publication_year=None,
            abstract=None,
            keywords=[],
            doi=None,
            file_path=str(dest_path),
            file_name=filename,
            file_size=len(content),
            sha256=file_hash,
            processing_status="queued",
            processing_error=None,
            progress=0,
            sections=[],
            summary=None,
            chunk_count=0,
            chunks=[],
            uploaded_at=datetime.utcnow().isoformat()
        )

        save_paper(paper_id, record.model_dump())
        existing_hashes[file_hash] = record.model_dump()
        uploaded_records.append(record)

        # Trigger background pipeline
        from backend.services.pdf_extractor import run_paper_pipeline_background
        background_tasks.add_task(run_paper_pipeline_background, paper_id)

    return APIResponse(success=True, data=uploaded_records, error=None)

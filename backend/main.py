import logging
import os
import sys
from pathlib import Path
from typing import Dict, Any

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.models.schemas import APIResponse, DashboardStats
from backend.utils.storage import (
    get_all_papers, get_history, DATA_DIR, UPLOADS_DIR, REPORTS_DIR
)

# Setup logging
LOGS_DIR = Path(__file__).resolve().parent / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)
log_file = LOGS_DIR / "app.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(log_file), encoding="utf-8")
    ]
)
logger = logging.getLogger("evi_re.main")

app = FastAPI(
    title="Evidence-Based Research Paper Intelligence Platform",
    description="End-to-end local NLP platform for paper intelligence, search, Q&A, comparison and gap analysis.",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTPException on {request.url.path}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "data": None, "error": str(exc.detail)}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled exception on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"success": False, "data": None, "error": f"Internal Server Error: {str(exc)}"}
    )

# Health endpoint
@app.get("/api/health", response_model=APIResponse[Dict[str, Any]])
async def health_check():
    papers = get_all_papers()
    total = len(papers)
    completed = sum(1 for p in papers.values() if p.get("processing_status") == "completed")
    return APIResponse(
        success=True,
        data={
            "status": "online",
            "version": "1.0.0",
            "total_papers": total,
            "processed_papers": completed,
            "storage_path": str(DATA_DIR)
        },
        error=None
    )


@app.post("/api/system/reindex", response_model=APIResponse[Dict[str, Any]])
async def reindex_all_vectors():
    """Rebuild FAISS vector index from stored chunk embeddings (re-embeds if missing)."""
    from backend.services.embedding_service import get_vector_store
    vs = get_vector_store()
    count = vs.rebuild_from_storage()
    return APIResponse(
        success=True,
        data={"reindexed_vectors": count},
        error=None
    )

# Dashboard stats endpoint
@app.get("/api/dashboard/stats", response_model=APIResponse[DashboardStats])
async def get_dashboard_stats():
    papers = get_all_papers()
    history = get_history()

    total_papers = len(papers)
    processed_papers = 0
    failed_papers = 0
    total_chunks = 0
    years_dict = {}
    topic_counts = {}
    algo_counts = {}

    recent_papers = []
    
    # Sort papers by uploaded_at descending
    sorted_papers = sorted(
        papers.values(),
        key=lambda x: x.get("uploaded_at", ""),
        reverse=True
    )

    for p in sorted_papers:
        status = p.get("processing_status", "queued")
        if status == "completed":
            processed_papers += 1
            chunks = p.get("chunks", [])
            total_chunks += len(chunks)
            
            # Year count
            yr = p.get("publication_year")
            if yr:
                years_dict[str(yr)] = years_dict.get(str(yr), 0) + 1

            # Keywords / Topics
            for kw in p.get("keywords", []):
                cleaned_kw = kw.strip().title()
                if cleaned_kw and len(cleaned_kw) > 2:
                    topic_counts[cleaned_kw] = topic_counts.get(cleaned_kw, 0) + 1

            # Summary algorithms
            summary = p.get("summary") or {}
            algos_str = summary.get("algorithms", "")
            if algos_str and algos_str != "Not found":
                for item in algos_str.split(","):
                    algo = item.strip().title()
                    if algo and len(algo) > 2 and algo.lower() != "various":
                        algo_counts[algo] = algo_counts.get(algo, 0) + 1
        elif status == "failed":
            failed_papers += 1

        if len(recent_papers) < 5:
            recent_papers.append({
                "paper_id": p.get("paper_id"),
                "title": p.get("title") or p.get("file_name"),
                "authors": p.get("authors", []),
                "year": p.get("publication_year"),
                "status": status,
                "uploaded_at": p.get("uploaded_at")
            })

    # Prepare top topics
    top_topics = [
        {"topic": k, "count": v}
        for k, v in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:6]
    ]

    # Prepare top algorithms
    top_algorithms = [
        {"algorithm": k, "count": v}
        for k, v in sorted(algo_counts.items(), key=lambda x: x[1], reverse=True)[:6]
    ]

    # Prepare papers by year
    papers_by_year = [
        {"year": k, "count": v}
        for k, v in sorted(years_dict.items(), key=lambda x: x[0])
    ]

    recent_searches = [
        {
            "query": h.get("question") or h.get("query"),
            "timestamp": h.get("timestamp"),
            "has_answer": bool(h.get("answer"))
        }
        for h in history[:5]
    ]

    stats = DashboardStats(
        total_papers=total_papers,
        processed_papers=processed_papers,
        failed_papers=failed_papers,
        total_chunks=total_chunks,
        total_questions_asked=len(history),
        top_topics=top_topics,
        top_algorithms=top_algorithms,
        papers_by_year=papers_by_year,
        recent_papers=recent_papers,
        recent_searches=recent_searches
    )

    return APIResponse(success=True, data=stats, error=None)

# Import and attach routers
from backend.routes.upload import router as upload_router
from backend.routes.papers import router as papers_router
from backend.routes.search import router as search_router
from backend.routes.comparison import router as comparison_router
from backend.routes.gap_analysis import router as gap_analysis_router
from backend.routes.reports import router as reports_router

app.include_router(upload_router, prefix="/api", tags=["Upload"])
app.include_router(papers_router, prefix="/api", tags=["Papers"])
app.include_router(search_router, prefix="/api", tags=["Search & QA"])
app.include_router(comparison_router, prefix="/api", tags=["Comparison"])
app.include_router(gap_analysis_router, prefix="/api", tags=["Gap Analysis"])
app.include_router(reports_router, prefix="/api", tags=["Reports"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)

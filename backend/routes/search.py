import logging
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException

from backend.models.schemas import (
    APIResponse, SearchRequest, SearchResponseData,
    AskRequest, AskResponseData
)
from backend.services.semantic_search import search_corpus
from backend.services.question_answering import answer_question
from backend.utils.storage import get_history, clear_history

logger = logging.getLogger("evi_re.routes.search")
router = APIRouter()

@router.post("/search", response_model=APIResponse[SearchResponseData])
async def search_endpoint(request: SearchRequest):
    """Semantic cosine similarity search over indexed chunks."""
    try:
        results = search_corpus(request)
        return APIResponse(success=True, data=results, error=None)
    except Exception as e:
        logger.exception(f"Semantic search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ask", response_model=APIResponse[AskResponseData])
async def ask_endpoint(request: AskRequest):
    """
    Evidence-grounded Question Answering.
    Extracts answers strictly from retrieved passages with paper, page, and section citations.
    """
    try:
        response_data = answer_question(request)
        return APIResponse(success=True, data=response_data, error=None)
    except Exception as e:
        logger.exception(f"Q&A failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history", response_model=APIResponse[List[Dict[str, Any]]])
async def get_history_endpoint():
    """Retrieve locally stored question and search history."""
    try:
        history = get_history()
        return APIResponse(success=True, data=history, error=None)
    except Exception as e:
        logger.exception(f"Error fetching history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history", response_model=APIResponse[Dict[str, Any]])
async def clear_history_endpoint():
    """Clear locally stored search and question history."""
    try:
        clear_history()
        return APIResponse(success=True, data={"cleared": True}, error=None)
    except Exception as e:
        logger.exception(f"Error clearing history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

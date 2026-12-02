import logging
from fastapi import APIRouter, HTTPException

from backend.models.schemas import APIResponse, GapAnalysisRequest, GapAnalysisResponseData
from backend.services.gap_analyzer import analyze_research_gaps

logger = logging.getLogger("evi_re.routes.gap_analysis")
router = APIRouter()

@router.post("/gap-analysis", response_model=APIResponse[GapAnalysisResponseData])
async def gap_analysis_endpoint(request: GapAnalysisRequest):
    """
    Synthesize research gaps, recurring limitations, and unexplored
    intersections (Algorithm x Dataset x Topic) across the corpus.
    """
    try:
        gap_results = analyze_research_gaps(request)
        return APIResponse(success=True, data=gap_results, error=None)
    except Exception as e:
        logger.exception(f"Gap analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

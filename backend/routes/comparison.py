import logging
from fastapi import APIRouter, HTTPException

from backend.models.schemas import APIResponse, CompareRequest, CompareResponseData
from backend.services.paper_comparator import compare_selected_papers

logger = logging.getLogger("evi_re.routes.comparison")
router = APIRouter()

@router.post("/compare", response_model=APIResponse[CompareResponseData])
async def compare_endpoint(request: CompareRequest):
    """
    Compare 2 or more selected papers side by side across methodology,
    algorithms, datasets, metrics, and compute pairwise similarities.
    """
    if len(request.paper_ids) < 2:
        raise HTTPException(status_code=400, detail="At least 2 papers must be selected for comparison.")

    try:
        comparison_result = compare_selected_papers(request)
        return APIResponse(success=True, data=comparison_result, error=None)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.exception(f"Comparison failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

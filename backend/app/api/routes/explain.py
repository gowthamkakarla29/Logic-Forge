"""Optional Gemini explanation route."""
from fastapi import APIRouter, HTTPException

from app.gemini import GeminiConfigurationError, GeminiServiceError
from app.models.explanation import ExplainRequest, ExplainResponse
from app.services.explain_service import explain

router = APIRouter(prefix="/api", tags=["ai explanation"])


@router.post("/explain", response_model=ExplainResponse)
def explain_boolean_analysis(request: ExplainRequest) -> ExplainResponse:
    try:
        return explain(request.analysis)
    except GeminiConfigurationError as exc:
        raise HTTPException(status_code=503, detail={"code": "GEMINI_NOT_CONFIGURED", "message": str(exc)}) from exc
    except GeminiServiceError as exc:
        raise HTTPException(status_code=502, detail={"code": "GEMINI_UNAVAILABLE", "message": str(exc)}) from exc

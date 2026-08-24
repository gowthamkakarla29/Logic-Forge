"""HTTP route for deterministic Boolean analysis."""
from fastapi import APIRouter

from app.models.analysis import AnalyzeRequest, AnalyzeResponse
from app.services.analyze_service import analyze

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_boolean_function(request: AnalyzeRequest) -> AnalyzeResponse:
    return analyze(request)

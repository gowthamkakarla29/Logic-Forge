from fastapi import APIRouter, HTTPException
from app.gemini import GeminiConfigurationError, GeminiServiceError
from app.models.natural_language import NaturalLanguageRequest, NaturalLanguageInterpretation, TutorRequest, TutorResponse
from app.services.natural_language_service import interpret_question
from app.services.tutor_service import tutor_answer

router = APIRouter(prefix="/api", tags=["ai interaction"])

@router.post("/interpret", response_model=NaturalLanguageInterpretation)
def interpret(request: NaturalLanguageRequest):
    try:
        return interpret_question(request.question)
    except GeminiConfigurationError as exc:
        raise HTTPException(status_code=503, detail={"code":"GEMINI_NOT_CONFIGURED","message":str(exc)}) from exc
    except GeminiServiceError as exc:
        raise HTTPException(status_code=502, detail={"code":"GEMINI_UNAVAILABLE","message":str(exc)}) from exc

@router.post("/tutor", response_model=TutorResponse)
def tutor(request: TutorRequest):
    try:
        return tutor_answer(request.analysis, request.question)
    except GeminiConfigurationError as exc:
        raise HTTPException(status_code=503, detail={"code":"GEMINI_NOT_CONFIGURED","message":str(exc)}) from exc
    except GeminiServiceError as exc:
        raise HTTPException(status_code=502, detail={"code":"GEMINI_UNAVAILABLE","message":str(exc)}) from exc

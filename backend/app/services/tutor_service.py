from __future__ import annotations
from app.gemini import GeminiClient
from app.models.natural_language import TutorResponse


def tutor_answer(analysis: dict, question: str, client: GeminiClient | None = None) -> TutorResponse:
    gemini = client or GeminiClient()
    compact = {
        "variables": analysis.get("variables"),
        "original_expression": analysis.get("original_expression"),
        "simplified_expression": analysis.get("simplified_expression"),
        "sop": analysis.get("sop"),
        "pos": analysis.get("pos"),
        "kmap": analysis.get("kmap"),
        "verification": analysis.get("verification"),
    }
    prompt = f"""You are an interactive digital-logic tutor. Answer the student's specific follow-up question using ONLY the verified analysis context below.
Do not merely repeat the question. Teach like a good human tutor: point to concrete K-map groups, literals, truth-table behavior, or gate transformations. Be concise but useful. No LaTeX and no dollar-sign math delimiters. Use plain Boolean notation.

Verified context:
{compact}

Student question: {question}
"""
    return TutorResponse(answer=gemini.generate(prompt), model=str(gemini.model))

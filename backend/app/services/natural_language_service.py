from __future__ import annotations
import json, re
from app.gemini import GeminiClient, GeminiServiceError
from app.models.natural_language import NaturalLanguageInterpretation


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1:
        raise GeminiServiceError("Gemini did not return a structured interpretation.")
    try:
        return json.loads(cleaned[start:end+1])
    except json.JSONDecodeError as exc:
        raise GeminiServiceError("Gemini returned invalid structured interpretation data.") from exc


def interpret_question(question: str, client: GeminiClient | None = None) -> NaturalLanguageInterpretation:
    gemini = client or GeminiClient()
    prompt = f"""You are converting an English digital-logic requirement into a Boolean expression.
Return JSON ONLY. No markdown.
Schema:
{{"variables":["A","B"],"expression":"A'B + C","explanation":"brief human explanation","ambiguity_notes":[],"assumptions":[]}}
Rules:
- Use single uppercase variable letters A-F in the expression.
- Allowed notation: postfix ' for NOT, juxtaposition for AND, + for OR, parentheses.
- If the text names concepts, assign memorable single-letter variables and explain the mapping.
- Preserve override words like unless, only if, must deny, except, always.
- If ambiguous, make the smallest reasonable assumptions and list them.
- Do not simplify aggressively; produce a faithful logical interpretation.

English requirement:
{question}
"""
    data = _extract_json(gemini.generate(prompt))
    return NaturalLanguageInterpretation(
        variables=data.get("variables", []),
        expression=data.get("expression", ""),
        explanation=data.get("explanation", ""),
        ambiguity_notes=data.get("ambiguity_notes", []),
        assumptions=data.get("assumptions", []),
        model=str(gemini.model),
    )

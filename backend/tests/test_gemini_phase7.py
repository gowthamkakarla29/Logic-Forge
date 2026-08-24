from __future__ import annotations

from fastapi.testclient import TestClient

from app.gemini.client import GeminiClient, GeminiConfigurationError, _extract_text
from app.main import app
from app.models.analysis import AnalyzeResponse
from app.models.explanation import ExplainResponse
from app.services.explain_service import build_explanation_prompt, explain


def _analysis() -> AnalyzeResponse:
    client = TestClient(app)
    response = client.post('/api/analyze', json={"type": "expression", "expression": "A'B + AC"})
    assert response.status_code == 200
    return AnalyzeResponse.model_validate(response.json())


def test_prompt_uses_verified_backend_data():
    analysis = _analysis()
    prompt = build_explanation_prompt(analysis)
    assert analysis.original_expression in prompt
    assert analysis.simplified_expression in prompt
    assert analysis.sop in prompt
    assert analysis.pos in prompt
    assert "deterministic backend is the authority" in prompt
    assert "All equivalent: True" in prompt


def test_explain_service_uses_injected_client():
    class FakeClient:
        model = "fake-model"
        def generate(self, prompt: str) -> str:
            assert "Original expression" in prompt
            return "Verified explanation"

    result = explain(_analysis(), client=FakeClient())
    assert result == ExplainResponse(explanation="Verified explanation", model="fake-model")


def test_unconfigured_client_fails_before_network():
    client = GeminiClient(api_key=None)
    client.api_key = None
    try:
        client.generate("hello")
    except GeminiConfigurationError:
        pass
    else:
        raise AssertionError("Expected GeminiConfigurationError")


def test_extract_text_combines_candidate_parts():
    data = {"candidates": [{"content": {"parts": [{"text": "One"}, {"text": "Two"}]}}]}
    assert _extract_text(data) == "One\nTwo"


def test_explain_endpoint_reports_not_configured(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    analysis = _analysis()
    client = TestClient(app)
    response = client.post('/api/explain', json={"analysis": analysis.model_dump()})
    assert response.status_code == 503
    body = response.json()
    assert body["detail"]["code"] == "GEMINI_NOT_CONFIGURED"

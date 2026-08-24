"""Thin server-side client for the Google Gemini generateContent REST API."""
from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any

import httpx

from app.config import get_gemini_api_key, get_gemini_model


class GeminiError(Exception):
    """Base class for Gemini integration errors."""


class GeminiConfigurationError(GeminiError):
    """Raised when Gemini is requested without server-side configuration."""


class GeminiServiceError(GeminiError):
    """Raised when Gemini cannot provide a usable explanation."""


@dataclass(slots=True)
class GeminiClient:
    """Minimal Gemini client with bounded timeout and transient retry handling."""

    api_key: str | None = None
    model: str | None = None
    timeout_seconds: float = 30.0
    max_retries: int = 2

    def __post_init__(self) -> None:
        self.api_key = self.api_key or get_gemini_api_key()
        self.model = self.model or get_gemini_model()

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise GeminiConfigurationError(
                "Gemini is not configured on the backend. Set GEMINI_API_KEY in the server environment."
            )

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
        }
        payload: dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": 1400},
        }

        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    response = client.post(url, headers=headers, json=payload)

                if response.status_code in {429, 500, 502, 503, 504} and attempt < self.max_retries:
                    time.sleep(0.5 * (2**attempt))
                    continue

                response.raise_for_status()
                data = response.json()
                text = _extract_text(data)
                if not text:
                    raise GeminiServiceError("Gemini returned an empty explanation.")
                return text.strip()

            except httpx.HTTPStatusError as exc:
                last_error = exc
                if exc.response.status_code not in {429, 500, 502, 503, 504} or attempt >= self.max_retries:
                    break
                time.sleep(0.5 * (2**attempt))
            except httpx.RequestError as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    break
                time.sleep(0.5 * (2**attempt))
            except (ValueError, GeminiServiceError) as exc:
                last_error = exc
                break

        raise GeminiServiceError("Gemini explanation is temporarily unavailable.") from last_error


def _extract_text(data: dict[str, Any]) -> str:
    pieces: list[str] = []
    for candidate in data.get("candidates", []):
        content = candidate.get("content", {})
        for part in content.get("parts", []):
            text = part.get("text")
            if isinstance(text, str):
                pieces.append(text)
    return "\n".join(pieces)

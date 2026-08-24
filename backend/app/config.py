"""Application configuration for the FastAPI layer."""
from __future__ import annotations

import os
from dotenv import load_dotenv

# Load backend/.env during local development. Environment variables provided by
# Render/Railway/etc. still take precedence when the app is deployed.
load_dotenv()


def get_allowed_origins() -> list[str]:
    """Return CORS origins from ALLOWED_ORIGINS, with a safe dev default."""
    raw = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173")
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return origins or ["http://localhost:5173"]


def get_gemini_api_key() -> str | None:
    """Return the server-side Gemini API key, if configured."""
    value = os.getenv("GEMINI_API_KEY", "").strip()
    return value or None


def get_gemini_model() -> str:
    """Return the configured Gemini model name."""
    return os.getenv("GEMINI_MODEL", "gemini-3.6-flash").strip() or "gemini-3.6-flash"

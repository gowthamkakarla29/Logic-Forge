"""Schemas for the optional Gemini explanation endpoint."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.models.analysis import AnalyzeResponse


class ExplainRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    analysis: AnalyzeResponse


class ExplainResponse(BaseModel):
    explanation: str
    model: str

from __future__ import annotations
from pydantic import BaseModel, Field

class NaturalLanguageRequest(BaseModel):
    question: str = Field(min_length=3, max_length=3000)

class NaturalLanguageInterpretation(BaseModel):
    variables: list[str]
    expression: str
    explanation: str
    ambiguity_notes: list[str] = []
    assumptions: list[str] = []
    model: str

class TutorRequest(BaseModel):
    analysis: dict
    question: str = Field(min_length=2, max_length=1000)

class TutorResponse(BaseModel):
    answer: str
    model: str

"""FastAPI application entry point."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes.analyze import router as analyze_router
from app.api.routes.explain import router as explain_router
from app.api.routes.natural_language import router as natural_language_router
from app.boolean_engine import (
    BooleanEngineError,
    InvalidExpression,
    InvalidInputValue,
    InvalidMaxterm,
    InvalidMinterm,
    InvalidTruthTable,
    InvalidVariable,
    MissingVariable,
    TooManyVariables,
)
from app.config import get_allowed_origins

app = FastAPI(
    title="Boolean Logic Analyzer API",
    version="0.9.0",
    description=(
        "Deterministic Boolean simplification, truth-table generation, circuit "
        "construction, and exhaustive equivalence verification."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

_ERROR_CODES = {
    InvalidExpression: "PARSE_ERROR",
    InvalidVariable: "INVALID_VARIABLE",
    InvalidMinterm: "INVALID_MINTERM",
    InvalidMaxterm: "INVALID_MAXTERM",
    InvalidTruthTable: "INVALID_TRUTH_TABLE",
    TooManyVariables: "TOO_MANY_VARIABLES",
    MissingVariable: "MISSING_VARIABLE",
    InvalidInputValue: "INVALID_INPUT_VALUE",
}


@app.exception_handler(BooleanEngineError)
async def boolean_engine_error_handler(request: Request, exc: BooleanEngineError):
    code = next(
        (value for exc_type, value in _ERROR_CODES.items() if isinstance(exc, exc_type)),
        "BOOLEAN_ENGINE_ERROR",
    )
    return JSONResponse(
        status_code=400,
        content={"error": {"code": code, "message": str(exc), "details": None}},
    )


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request body failed validation",
                "details": exc.errors(),
            }
        },
    )


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(analyze_router)
app.include_router(explain_router)
app.include_router(natural_language_router)

"""
Structured exceptions for the Boolean engine.

Every user-facing failure mode raises one of these (never a bare
ValueError/KeyError/IndexError leaking out of the engine), so that a future
FastAPI layer (Phase 3) can catch `BooleanEngineError` and map each subtype
to a stable error `code` in the API error envelope without string-matching
on message text.
"""


class BooleanEngineError(Exception):
    """Base class for all Boolean-engine errors."""


class InvalidExpression(BooleanEngineError):
    """Raised when an expression string cannot be parsed."""


class InvalidVariable(BooleanEngineError):
    """Raised for malformed, duplicate, or undeclared variable names."""


class InvalidMinterm(BooleanEngineError):
    """Raised for out-of-range, duplicate, or conflicting minterms."""


class InvalidMaxterm(BooleanEngineError):
    """Raised for out-of-range, duplicate, or conflicting maxterms."""


class InvalidTruthTable(BooleanEngineError):
    """Raised for structurally invalid truth-table input (wrong row count,
    wrong row length, duplicate rows, missing rows)."""


class TooManyVariables(BooleanEngineError):
    """Raised when the requested variable count exceeds MAX_VARIABLES."""


class MissingVariable(BooleanEngineError):
    """Raised when evaluate() is called with an assignment that doesn't
    cover every variable referenced by the expression tree."""


class InvalidInputValue(BooleanEngineError):
    """Raised for malformed 0/1 values (e.g. in truth-table rows)."""

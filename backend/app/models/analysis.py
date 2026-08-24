"""Pydantic contracts for Boolean analysis API requests and responses."""
from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ExpressionAnalyzeRequest(StrictModel):
    type: Literal["expression"]
    expression: str
    variables: list[str] | None = None


class MintermAnalyzeRequest(StrictModel):
    type: Literal["minterms"]
    variables: list[str]
    minterms: list[int]
    dont_cares: list[int] = Field(default_factory=list)


class MaxtermAnalyzeRequest(StrictModel):
    type: Literal["maxterms"]
    variables: list[str]
    maxterms: list[int]
    dont_cares: list[int] = Field(default_factory=list)


class TruthTableInputRow(StrictModel):
    inputs: list[Any]
    output: Any


class TruthTableAnalyzeRequest(StrictModel):
    type: Literal["truth_table"]
    variables: list[str]
    rows: list[TruthTableInputRow]


class KMapInputCell(StrictModel):
    index: int
    value: Any


class KMapAnalyzeRequest(StrictModel):
    type: Literal["kmap"]
    variables: list[str]
    cells: list[KMapInputCell]


AnalyzeRequest = Annotated[
    ExpressionAnalyzeRequest
    | MintermAnalyzeRequest
    | MaxtermAnalyzeRequest
    | TruthTableAnalyzeRequest
    | KMapAnalyzeRequest,
    Field(discriminator="type"),
]


class TruthTableResultRow(BaseModel):
    inputs: dict[str, int]
    original: int
    simplified: int


class CircuitNodeResponse(BaseModel):
    id: str
    type: str
    label: str = ""
    value: int | None = None


class CircuitEdgeResponse(BaseModel):
    id: str
    source: str
    target: str
    target_port: int | None = None


class CircuitGraphResponse(BaseModel):
    nodes: list[CircuitNodeResponse]
    edges: list[CircuitEdgeResponse]


class VerificationMismatch(BaseModel):
    representation: str
    inputs: dict[str, int]
    expected: int
    actual: int


class VerificationResponse(BaseModel):
    original_vs_simplified: bool
    original_vs_basic: bool
    original_vs_nand: bool
    original_vs_nor: bool
    all_equivalent: bool
    mismatches: list[VerificationMismatch]


class KMapCell(BaseModel):
    row: int
    col: int
    index: int
    value: int | str
    bits: str

class KMapGroupCell(BaseModel):
    index: int
    row: int
    col: int

class KMapGroup(BaseModel):
    id: str
    term: str
    cells: list[KMapGroupCell]
    size: int

class KMapResponse(BaseModel):
    supported: bool
    variables: list[str]
    row_variables: list[str]
    column_variables: list[str]
    row_codes: list[str]
    column_codes: list[str]
    cells: list[KMapCell]
    groups: list[KMapGroup]
    simplified_expression: str
    note: str

class AnalyzeResponse(BaseModel):
    input_type: str
    variables: list[str]
    original_expression: str
    simplified_expression: str
    sop: str
    pos: str
    truth_table: list[TruthTableResultRow]
    basic_circuit: CircuitGraphResponse
    nand_circuit: CircuitGraphResponse
    nor_circuit: CircuitGraphResponse
    verification: VerificationResponse
    kmap: KMapResponse | None = None


class ErrorBody(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody

"""End-to-end orchestration for Boolean-function analysis."""
from __future__ import annotations

from app.boolean_engine import (
    collect_variables,
    from_maxterms,
    from_minterms,
    from_truth_table,
    generate_truth_table,
    parse_expression,
    simplify_expression,
    to_string,
)
from app.boolean_engine.kmap import build_kmap
from app.circuit import (
    build_basic_circuit,
    build_nand_circuit,
    build_nor_circuit,
    verify_all,
)
from app.models.analysis import (
    AnalyzeRequest,
    AnalyzeResponse,
    ExpressionAnalyzeRequest,
    MaxtermAnalyzeRequest,
    MintermAnalyzeRequest,
    TruthTableAnalyzeRequest,
    KMapAnalyzeRequest,
)


def _normalize_request(request: AnalyzeRequest):
    """Convert any API input mode to one original AST plus stable variables."""
    if isinstance(request, ExpressionAnalyzeRequest):
        original = parse_expression(request.expression, variables=request.variables)
        variables = (
            list(request.variables)
            if request.variables is not None
            else sorted(collect_variables(original))
        )
        return original, variables

    if isinstance(request, MintermAnalyzeRequest):
        variables = list(request.variables)
        return from_minterms(variables, request.minterms, request.dont_cares), variables

    if isinstance(request, MaxtermAnalyzeRequest):
        variables = list(request.variables)
        return from_maxterms(variables, request.maxterms, request.dont_cares), variables

    if isinstance(request, TruthTableAnalyzeRequest):
        variables = list(request.variables)
        rows = [row.model_dump() for row in request.rows]
        return from_truth_table(variables, rows), variables

    if isinstance(request, KMapAnalyzeRequest):
        variables = list(request.variables)
        n = len(variables)
        total = 1 << n
        if len(request.cells) != total:
            from app.boolean_engine.exceptions import InvalidTruthTable
            raise InvalidTruthTable(f"Expected exactly {total} K-map cells for {n} variables, got {len(request.cells)}")
        by_index = {cell.index: cell.value for cell in request.cells}
        if set(by_index) != set(range(total)):
            from app.boolean_engine.exceptions import InvalidTruthTable
            raise InvalidTruthTable("K-map cells must contain each minterm index exactly once")
        rows = []
        for index in range(total):
            inputs = [(index >> (n - bit - 1)) & 1 for bit in range(n)]
            rows.append({"inputs": inputs, "output": by_index[index]})
        return from_truth_table(variables, rows), variables

    raise TypeError(f"Unsupported analyze request type: {type(request)!r}")



def _dont_cares_from_request(request: AnalyzeRequest) -> set[int]:
    if isinstance(request, (MintermAnalyzeRequest, MaxtermAnalyzeRequest)):
        return set(request.dont_cares)
    if isinstance(request, TruthTableAnalyzeRequest):
        markers = {None, "d", "D", "-", "x", "X"}
        out: set[int] = set()
        for row in request.rows:
            if row.output in markers:
                idx = 0
                for bit in row.inputs:
                    idx = (idx << 1) | int(bit)
                out.add(idx)
        return out
    if isinstance(request, KMapAnalyzeRequest):
        return {cell.index for cell in request.cells if cell.value in {None, "d", "D", "-", "x", "X"}}
    return set()

def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    """Run the complete deterministic analysis pipeline."""
    original, variables = _normalize_request(request)
    simplification = simplify_expression(original, variables)

    basic = build_basic_circuit(simplification["simplified_tree"])
    nand = build_nand_circuit(simplification["sop_tree"], variables)
    nor = build_nor_circuit(simplification["pos_tree"], variables)

    verification = verify_all(
        original,
        simplification["simplified_tree"],
        basic,
        nand,
        nor,
        variables,
    )

    kmap = build_kmap(variables, original, simplification["sop_tree"], _dont_cares_from_request(request))

    truth_table = generate_truth_table(
        variables,
        original,
        simplification["simplified_tree"],
    )

    return AnalyzeResponse(
        input_type=request.type,
        variables=variables,
        original_expression=to_string(original),
        simplified_expression=simplification["simplified"],
        sop=simplification["sop"],
        pos=simplification["pos"],
        truth_table=truth_table,
        basic_circuit=basic.to_dict(),
        nand_circuit=nand.to_dict(),
        nor_circuit=nor.to_dict(),
        verification=verification,
        kmap=kmap,
    )

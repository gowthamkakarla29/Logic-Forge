"""Build a constrained explanation prompt from an already verified analysis result."""
from __future__ import annotations

from app.gemini import GeminiClient
from app.models.analysis import AnalyzeResponse
from app.models.explanation import ExplainResponse


def build_explanation_prompt(analysis: AnalyzeResponse) -> str:
    rows = []
    for row in analysis.truth_table:
        inputs = ", ".join(f"{name}={value}" for name, value in row.inputs.items())
        rows.append(f"- {inputs} -> F={row.original}")

    verification = analysis.verification
    circuit_summary = (
        f"Basic circuit: {len(analysis.basic_circuit.nodes)} nodes, {len(analysis.basic_circuit.edges)} wires.\n"
        f"NAND-only circuit: {len(analysis.nand_circuit.nodes)} nodes, {len(analysis.nand_circuit.edges)} wires.\n"
        f"NOR-only circuit: {len(analysis.nor_circuit.nodes)} nodes, {len(analysis.nor_circuit.edges)} wires."
    )

    return f"""You are an educational digital-logic tutor.
Explain ONLY the already-computed and already-verified result below. Do not recompute a different answer and do not contradict the supplied truth table. If you mention equivalence, base it on the supplied exhaustive verification result.

Use concise, student-friendly sections. FORMAT RULES: do not use LaTeX, dollar-sign math delimiters, or Markdown tables. Use simple Markdown headings (##), bullet points, bold text sparingly, and plain Boolean notation such as A'B + AC.
1. What the function means
2. How the simplification should be understood
3. How the basic AND/OR/NOT implementation works
4. How the NAND-only implementation works conceptually
5. How the NOR-only implementation works conceptually
6. Why the implementations are equivalent

Original expression: {analysis.original_expression}
Simplified expression: {analysis.simplified_expression}
SOP: {analysis.sop}
POS: {analysis.pos}
Variables: {', '.join(analysis.variables)}

Truth table:
{chr(10).join(rows)}

{circuit_summary}

Verification:
- Original vs simplified: {verification.original_vs_simplified}
- Original vs basic: {verification.original_vs_basic}
- Original vs NAND: {verification.original_vs_nand}
- Original vs NOR: {verification.original_vs_nor}
- All equivalent: {verification.all_equivalent}

Important: the deterministic backend is the authority. Your role is explanation only.
"""


def explain(analysis: AnalyzeResponse, client: GeminiClient | None = None) -> ExplainResponse:
    gemini = client or GeminiClient()
    return ExplainResponse(
        explanation=gemini.generate(build_explanation_prompt(analysis)),
        model=str(gemini.model),
    )

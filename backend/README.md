# Boolean Logic Analyzer — Backend (Phase 3)

This backend contains the deterministic Boolean engine, circuit-generation engine, exhaustive equivalence verifier, and the FastAPI HTTP API.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open Swagger UI at `http://localhost:8000/docs`.

## API

### `POST /api/analyze`

Supported request types: `expression`, `minterms`, `maxterms`, `truth_table`.

Example:

```json
{
  "type": "expression",
  "variables": ["A", "B", "C"],
  "expression": "A'B + AC"
}
```

The response includes the simplified expression, SOP, POS, complete truth table, basic circuit graph, NAND-only graph, NOR-only graph, and exhaustive equivalence verification.

### `GET /health`

Returns `{ "status": "ok" }`.

## Tests

```bash
pytest -q
```

Gemini integration is intentionally deferred to a later phase. The AI will only explain already-verified deterministic results.

## Phase 7: Gemini explanation

The deterministic `/api/analyze` pipeline is unchanged. Gemini is optional and explanation-only.

1. Copy `.env.example` to `.env` (or set environment variables in your shell/deployment platform).
2. Set `GEMINI_API_KEY` to the private Google AI Studio key.
3. Optionally set `GEMINI_MODEL` (default: `gemini-3.7-flash`).
4. `POST /api/explain` with `{ "analysis": <AnalyzeResponse> }` after `/api/analyze` succeeds.

Never put `GEMINI_API_KEY` in the React frontend or any `VITE_*` variable.

# Boolean Logic Analyzer — Frontend (Phase 6)

React + Vite + TypeScript frontend for the deterministic FastAPI Boolean engine.

## Run locally

1. Start the backend on `http://localhost:8000`.
2. In `frontend/`, copy `.env.example` to `.env.local` if you need to change the API URL.
3. Install dependencies: `npm install`
4. Run: `npm run dev`

Open the Vite URL (normally `http://localhost:5173`).

## Phase 6 UX/UI

The interface now includes:
- premium responsive landing/analysis experience
- light/dark theme toggle with persistence
- richer four-mode input selector and quick expression examples
- polished loading, validation, and reset flows
- results overview metrics and verification status
- redesigned expression, truth-table, and mismatch presentation
- tabbed Basic/NAND/NOR circuit showcase
- interactive SVG circuit zoom + standalone SVG export
- mobile layouts and reduced-motion accessibility handling

The Boolean mathematics remains backend-owned and deterministic; frontend changes are presentational only.

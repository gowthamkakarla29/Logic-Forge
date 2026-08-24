# Phase 11 — K-map Input + Logic Reference Workspace

## Changes

- Removed the post-analysis Gemini explanation/tutor card from the visible results UI.
- Kept the English Question input and its Gemini-backed interpretation into a Boolean expression.
- Added **K-Map** as a sixth input mode. Users can fill a 2-, 3-, or 4-variable map directly and cycle cells through `0 → 1 → X`.
- Truth-table input now also cycles through `0 → 1 → X`, where X is a don't-care.
- Fixed the K-map matrix layout by giving the row-label column and column-label row dedicated cells; all map cells are now aligned uniformly.
- K-map output preserves don't-care cells as X and visually emphasizes mapped 1s and implicant group outlines.
- Removed the three-item capabilities strip below the hero.
- Added static educational sections for:
  - Half Adder
  - Half Subtractor
  - 2:1 Multiplexer
  - 4:1 Multiplexer
- Each reference section contains a description, truth/selection table, equation, and SVG gate/block diagram.
- Added backend support for `type: "kmap"` requests.

## Verification

Backend test suite: **170 passed, 0 failed**.

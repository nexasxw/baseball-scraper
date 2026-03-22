---
phase: 02-csv-generation
plan: 01
subsystem: testing
tags: [csv, dataclasses, unittest, deterministic-order]

# Dependency graph
requires:
  - phase: 01-source-intake
    provides: normalized base-card JSONL with preserved identifiers and cleaned player names
provides:
  - expanded base-card row model with fixed five-parallel contract
  - deterministic batch expansion helper for normalized record streams
affects: [02-csv-generation, csv-writer, validation]

# Tech tracking
tech-stack:
  added: []
  patterns: [explicit row dataclass, stable parallel-label tuple, stream-preserving expansion]

key-files:
  created: [src/baseball_scraper/csv_rows.py, tests/test_csv_rows.py]
  modified: [src/baseball_scraper/__init__.py]

key-decisions:
  - "Use a fixed five-label tuple in the exact phase-context order: Platinum 1/1, Printing Plate (Cyan) 1/1, Printing Plate (Magenta) 1/1, Printing Plate (Yellow) 1/1, Printing Plate (Black) 1/1."
  - "Represent each synthetic row as an explicit dataclass that copies all normalized source identity fields unchanged."
  - "Provide a batch expansion helper that preserves input order and returns an empty list for empty input."

patterns-established:
  - "Pattern 1: row-expansion helpers accept normalized records only; parsing and normalization stay upstream."
  - "Pattern 2: CSV-generation work uses deterministic list output rather than hidden iterator state."

requirements-completed: [CSV-02, DATA-02]

# Metrics
duration: 12min
completed: 2026-03-22
---

# Phase 2: CSV Generation Summary

**Deterministic five-row expansion for normalized base-card records with preserved source identity fields**

## Performance

- **Duration:** 12 min
- **Started:** 2026-03-22T01:34:46Z
- **Completed:** 2026-03-22T01:46:46Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments
- Added `ExpandedBaseCardRow` and the fixed `PARALLEL_LABELS` contract for the five synthetic parallels.
- Implemented `expand_base_card_record()` to copy normalized identity fields unchanged into each synthetic row.
- Implemented `expand_base_card_records()` to expand a normalized stream without reordering and with empty-input passthrough.

## Task Commits

Each task was committed atomically:

1. **Task 1: Define the expanded row schema and the five-parallel contract** - `349575f` (`feat`)
2. **Task 2: Add batch expansion helpers for the phase-2 input stream** - `3d96534` (`feat`)

## Files Created/Modified
- `src/baseball_scraper/csv_rows.py` - Expanded row model, fixed label order, and expansion helpers.
- `src/baseball_scraper/__init__.py` - Re-exported the new row-expansion symbols.
- `tests/test_csv_rows.py` - Regression tests for five-row expansion, label order, preserved fields, stream order, and empty input.

## Decisions Made
- Fixed the parallel-row order from the phase context and made it a named tuple constant.
- Kept the expansion layer source-order stable so later CSV writing can consume it directly.
- Modeled rows as explicit dataclasses instead of dicts so the later CSV writer can use a stable schema boundary.

## Deviations from Plan

None - plan executed exactly as specified.

## Issues Encountered
- The sandbox blocked the first git commit attempt because it could not create `.git/index.lock`; I retried with elevated permissions and committed the task changes successfully.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Phase 2 can now consume normalized records and expand them into deterministic five-row batches.
- The row-expansion contract is ready for the CSV writer plan to map into the final 10-column schema.

## Self-Check: PASSED
- Found summary file on disk.
- Found both task commit hashes in git log: `349575f`, `3d96534`.

---
*Phase: 02-csv-generation*
*Completed: 2026-03-22*

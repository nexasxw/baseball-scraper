# Baseball Checklist CSV Formatter

This repository contains the completed deliverable for the baseball checklist CSV job.

## What I Built

- A repeatable pipeline that reads the six fixed Topps baseball checklist sources
- Parsing and normalization for the base-card records
- Expansion of each base card into five synthetic 1-of-1 parallel rows
- A deterministic master CSV writer at `data/master.csv`
- Validation that checks row totals, expansion rules, and malformed input failures

## Final Output

- Master CSV: `data/master.csv`
- Build script: `scripts/build_base_cards.py`
- CSV writer: `src/baseball_scraper/csv_writer.py`
- Row expansion logic: `src/baseball_scraper/csv_rows.py`

## What Was Verified

- Full automated test suite passes
- The build script regenerates the same master CSV from the checked-in source data
- The final CSV contains 15,150 data rows
- The pipeline fails loudly if input shape changes or required fields are missing

## Key Supporting Files

- `tests/test_csv_rows.py`
- `tests/test_csv_writer.py`
- `tests/test_csv_validation.py`
- `tests/test_build_script.py`
- `.planning/ROADMAP.md`
- `.planning/STATE.md`
- `.planning/REQUIREMENTS.md`

## Summary

The project is complete and reproducible. The final CSV and the code to regenerate it are both included in this repository.

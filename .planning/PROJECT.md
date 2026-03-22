# Sports Card Checklist CSV Formatter

## What This Is

A repeatable scraper and formatter that turns six fixed baseball card checklist pages into a single master CSV in this repo. It extracts base-set cards from the 2022, 2023, and 2024 Topps Baseball and Update Series checklists, then expands each base card into five synthetic 1-of-1 parallel rows using a fixed 10-column schema.

## Core Value

Produce an accurate, deterministic 15,150-row CSV from the six specified checklists with no manual spreadsheet editing.

## Requirements

### Validated

- [x] Scrape or read the six specified base checklist pages for the 2022, 2023, and 2024 Topps Baseball Base Set and Update Series releases
- [x] Extract the card number and player name for every one of the 3,030 base cards
- [x] Generate exactly five rows per base card for a final output of exactly 15,150 rows
- [x] Preserve the exact 10-column CSV schema and exact constant field values required by the job
- [x] Provide a repeatable script in the repo that can regenerate the CSV
- [x] Clean player names so HTML entities and markup artifacts do not leak into the output

### Active

(None)

### Out of Scope

- Other sports or non-Topps brands — not part of the requested deliverable
- Other sets or inserts outside the six listed checklists — scope is fixed to the job spec
- Manual spreadsheet editing — the output must come from a repeatable script
- Alternate export formats such as XLSX or TSV — the deliverable is a single CSV

## Context

This is a data formatting job rather than a sports card knowledge project. The user only needs a clean database-ready CSV plus a script that can regenerate it inside this repository.

The source data comes from six fixed baseball checklist pages on TradingCardDB.com or CardboardConnection.com. The final file must contain only the requested five 1-of-1 parallel rows for each base card and must not include extra inserts, subsets, or cards from other releases.

## Constraints

- **Source scope**: Only the six named checklists are in scope — the job is defined by those pages
- **Data shape**: Final output must be exactly 15,150 rows — 3,030 base cards times five parallels
- **Schema**: The CSV column names and order must match the job spec exactly
- **Normalization**: Player names must be cleaned of HTML entities and special characters
- **Delivery**: The script and generated CSV must live in this repo

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Build a repeatable scraper/formatter script plus the master CSV | The user asked for both a deliverable file and something that can regenerate it | Complete |
| Limit scope to the six exact checklist releases provided | Keeps the project aligned to the job spec and prevents scope creep | Complete |
| Fetch checklist pages directly and cache raw source HTML for reruns | Keeps the pipeline deterministic while still reproducible | Complete |
| Preserve an explicit CSV writer contract and atomic master-file emission | Prevents schema drift and partial writes | Complete |
| Reject malformed normalized input and count drift before shipping | Makes the build repeatable and safe to rerun | Complete |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `$gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `$gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-03-22 after initialization*

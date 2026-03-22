# Roadmap: Sports Card Checklist CSV Formatter

## Overview

Build a repeatable pipeline that pulls six fixed Topps baseball checklist sources, normalizes the base-card data, expands each card into five synthetic 1-of-1 parallel rows, and writes a single repository-local master CSV. The first phase makes the source data reliable, the second phase turns that data into the exact CSV shape required by the job, and the third phase locks in validation so regeneration stays safe and deterministic.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Source Intake** - Resolve the six checklist sources and turn them into clean base-card records
- [x] **Phase 2: CSV Generation** - Expand base cards into the exact 15,150-row output and write the master CSV
- [x] **Phase 3: Validation** - Verify row counts, row expansion, and source drift handling

## Phase Details

### Phase 1: Source Intake
**Goal**: Resolve the six specified checklist pages, extract base-card records, and normalize source text into a structured intermediate dataset.
**Depends on**: Nothing (first phase)
**Requirements**: [SRC-01, SRC-02, DATA-01, DATA-02]
**Success Criteria** (what must be TRUE):
  1. The script can ingest all six fixed checklist sources without manual editing
  2. The script produces a structured base-card dataset for all 3,030 cards
  3. Player names are cleaned so HTML entities and markup artifacts do not appear in the records
**Plans**: 3 plans

Plans:
- [ ] 01-01: Resolve source URLs and fetch or cache the six checklist pages
- [ ] 01-02: Parse checklist rows into structured base-card records
- [ ] 01-03: Normalize identifiers and player names, then add parser tests

### Phase 2: CSV Generation
**Goal**: Transform the base-card dataset into the exact 15,150-row CSV and make the process repeatable inside the repo.
**Depends on**: Phase 1
**Requirements**: [CSV-01, CSV-02, CSV-03, TOOL-01, TOOL-02]
**Success Criteria** (what must be TRUE):
  1. Each base card expands into exactly five output rows
  2. The final CSV uses the exact 10-column schema and constant field values required by the job
  3. Running the script from the repo regenerates the same master CSV
**Plans**: 3 plans

Plans:
- [x] 02-01: Build the card-to-parallel expansion logic
- [x] 02-02: Write the CSV output layer with exact column ordering and constants
- [x] 02-03: Package the repeatable script and wire it to the repo output path

### Phase 3: Validation
**Goal**: Add hard checks so the pipeline verifies row counts, row expansion, and source drift before shipping.
**Depends on**: Phase 2
**Requirements**: [QA-01, QA-02, QA-03]
**Success Criteria** (what must be TRUE):
  1. The script verifies the final CSV contains exactly 15,150 rows
  2. The script verifies each base card expands into exactly five rows
  3. The script fails loudly if source structure changes or parsing breaks
**Plans**: 2 plans

Plans:
- [x] 03-01: Add validation checks for row totals, parallel labels, and schema order
- [x] 03-02: Harden error handling for missing or changed source checklist structure

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Source Intake | 3/3 | Complete | 2026-03-22 |
| 2. CSV Generation | 3/3 | Complete | 2026-03-22 |
| 3. Validation | 2/2 | Complete | 2026-03-22 |

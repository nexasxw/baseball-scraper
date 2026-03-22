# Requirements: Sports Card Checklist CSV Formatter

**Defined:** 2026-03-22
**Core Value:** Produce an accurate, deterministic 15,150-row CSV from the six specified checklists with no manual spreadsheet editing.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Source Intake

- [x] **SRC-01**: The script can fetch or read the six specified base checklist pages for the 2022, 2023, and 2024 Topps Baseball Base Set and Update Series releases
- [x] **SRC-02**: The script extracts the card number and player name for every base card in those six checklists

### CSV Output

- [x] **CSV-01**: The script generates exactly one master CSV with exactly 15,150 rows
- [x] **CSV-02**: Each base card expands into exactly five rows with these parallel labels: Platinum 1/1, Printing Plate (Cyan) 1/1, Printing Plate (Magenta) 1/1, Printing Plate (Yellow) 1/1, and Printing Plate (Black) 1/1
- [x] **CSV-03**: Every row uses the exact 10 columns in the required order, with Sport = Baseball, Brand = Topps, Subset_Insert = Base, Status = Unsurfaced, and Cert_Number blank

### Data Quality

- [x] **DATA-01**: Player_Name values are cleaned of HTML entities and markup artifacts
- [x] **DATA-02**: Card_Number and Set_Name values preserve the source checklist identifiers needed to distinguish Base Set and Update Series cards

### Delivery

- [x] **TOOL-01**: A repeatable script in the repo can regenerate the CSV from the source checklists
- [x] **TOOL-02**: The generated master CSV is written into this repository

### Validation

- [x] **QA-01**: The script verifies the final output contains exactly 15,150 rows
- [x] **QA-02**: The script verifies each base card expands into exactly five rows
- [x] **QA-03**: The script fails loudly if a source checklist changes shape or cannot be parsed cleanly

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

(None yet)

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Other sports or brands | The job is limited to baseball Topps checklists |
| Other sets or inserts | The scope is fixed to the six named base checklists |
| Manual spreadsheet editing | The deliverable must be reproducible by script |
| XLSX/TSV exports | The user requested one master CSV |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| SRC-01 | Phase 1 | Complete |
| SRC-02 | Phase 1 | Complete |
| DATA-01 | Phase 1 | Complete |
| DATA-02 | Phase 1 | Complete |
| CSV-01 | Phase 2 | Complete |
| CSV-02 | Phase 2 | Complete |
| CSV-03 | Phase 2 | Complete |
| TOOL-01 | Phase 2 | Complete |
| TOOL-02 | Phase 2 | Complete |
| QA-01 | Phase 2 | Complete |
| QA-02 | Phase 2 | Complete |
| QA-03 | Phase 2 | Complete |

**Coverage:**
- v1 requirements: 12 total
- Mapped to phases: 12
- Unmapped: 0 ✓

---
*Requirements defined: 2026-03-22*
*Last updated: 2026-03-22 after initialization*

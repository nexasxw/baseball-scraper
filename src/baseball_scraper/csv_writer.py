from __future__ import annotations

import csv
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Iterable

from baseball_scraper.csv_rows import ExpandedBaseCardRow, PARALLEL_LABELS, expand_base_card_records
from baseball_scraper.normalize import NormalizedBaseCardRecord

CSV_COLUMNS: tuple[str, ...] = (
    "Sport",
    "Brand",
    "Season",
    "Set_Name",
    "Card_Number",
    "Player_Name",
    "Parallel_Label",
    "Subset_Insert",
    "Status",
    "Cert_Number",
)

CSV_CONSTANTS: dict[str, str] = {
    "Sport": "Baseball",
    "Brand": "Topps",
    "Subset_Insert": "Base",
    "Status": "Unsurfaced",
    "Cert_Number": "",
}

EXPECTED_BASE_CARD_ROWS = 3030
EXPECTED_MASTER_ROWS = EXPECTED_BASE_CARD_ROWS * len(PARALLEL_LABELS)


def load_normalized_records(input_path: Path | str) -> list[NormalizedBaseCardRecord]:
    input_path = Path(input_path)
    records: list[NormalizedBaseCardRecord] = []
    with input_path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            raw = line.strip()
            if not raw:
                continue
            payload = json.loads(raw)
            try:
                records.append(NormalizedBaseCardRecord(**payload))
            except TypeError as exc:
                raise ValueError(f"invalid normalized record on line {line_number}: {exc}") from exc
    return records


def format_csv_row(row: ExpandedBaseCardRow) -> list[str]:
    return [
        CSV_CONSTANTS["Sport"],
        CSV_CONSTANTS["Brand"],
        str(row.season),
        row.set_name,
        row.card_number,
        row.player_name,
        row.parallel_label,
        CSV_CONSTANTS["Subset_Insert"],
        CSV_CONSTANTS["Status"],
        CSV_CONSTANTS["Cert_Number"],
    ]


def validate_normalized_record_count(records: list[NormalizedBaseCardRecord]) -> None:
    if len(records) != EXPECTED_BASE_CARD_ROWS:
        raise ValueError(
            "unexpected normalized record count: "
            f"expected {EXPECTED_BASE_CARD_ROWS}, got {len(records)}"
        )


def build_csv_rows(records: Iterable[NormalizedBaseCardRecord]) -> list[list[str]]:
    normalized_records = list(records)
    validate_normalized_record_count(normalized_records)
    expanded_rows = expand_base_card_records(normalized_records)
    if len(expanded_rows) != EXPECTED_MASTER_ROWS:
        raise ValueError(
            "unexpected master row count: "
            f"expected {EXPECTED_MASTER_ROWS}, got {len(expanded_rows)}"
        )
    return [format_csv_row(row) for row in expanded_rows]


def write_master_csv(records: Iterable[NormalizedBaseCardRecord], output_path: Path | str) -> int:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_csv_rows(records)
    with NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False, dir=str(output_path.parent)) as handle:
        temp_path = Path(handle.name)
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(CSV_COLUMNS)
        writer.writerows(rows)
    temp_path.replace(output_path)
    return len(rows)


__all__ = [
    "CSV_COLUMNS",
    "CSV_CONSTANTS",
    "EXPECTED_BASE_CARD_ROWS",
    "EXPECTED_MASTER_ROWS",
    "build_csv_rows",
    "format_csv_row",
    "load_normalized_records",
    "validate_normalized_record_count",
    "write_master_csv",
]

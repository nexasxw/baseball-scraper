#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from baseball_scraper.cache import DEFAULT_CACHE_DIR  # noqa: E402
from baseball_scraper.normalize import normalize_records, write_normalized_jsonl  # noqa: E402
from baseball_scraper.parser import (  # noqa: E402
    load_parsed_records_from_cache,
    write_parsed_jsonl,
)
from baseball_scraper.csv_writer import load_normalized_records, write_master_csv  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build parsed and normalized base-card JSONL.")
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument(
        "--parsed-output",
        type=Path,
        default=Path("data/intermediate/base_cards.parsed.jsonl"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/intermediate/base_cards.jsonl"),
    )
    parser.add_argument("--master-output", type=Path, default=Path("data/master.csv"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    parsed_records = load_parsed_records_from_cache(args.cache_dir)
    write_parsed_jsonl(parsed_records, args.parsed_output)

    normalized_records = normalize_records(parsed_records)
    write_normalized_jsonl(normalized_records, args.output)
    normalized_for_csv = load_normalized_records(args.output)
    written_rows = write_master_csv(normalized_for_csv, args.master_output)

    print(f"wrote {len(parsed_records)} parsed base-card rows")
    print(f"wrote {len(normalized_records)} normalized base-card rows")
    print(f"wrote {written_rows} master CSV rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

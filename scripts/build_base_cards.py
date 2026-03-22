#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from baseball_scraper.cache import DEFAULT_CACHE_DIR
from baseball_scraper.parser import parse_cached_checklists, write_parsed_jsonl

DEFAULT_PARSED_OUTPUT = Path("data/intermediate/base_cards.parsed.jsonl")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Parse cached checklist pages into JSONL")
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_PARSED_OUTPUT)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    records = parse_cached_checklists(args.cache_dir)
    write_parsed_jsonl(records, args.output)
    print(f"wrote {len(records)} parsed base-card rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


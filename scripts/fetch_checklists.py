#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from baseball_scraper.cache import DEFAULT_CACHE_DIR, fetch_and_cache_checklists


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch and cache checklist pages")
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help="Directory where cached checklist pages and manifest should be written",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    pages = fetch_and_cache_checklists(args.cache_dir)
    print(f"cached {len(pages)} checklist pages in {args.cache_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


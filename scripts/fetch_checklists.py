#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from baseball_scraper.cache import DEFAULT_CACHE_DIR, cache_all_sources  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch and cache TCDB checklist pages.")
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--force", action="store_true", help="Refetch even when cached.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    pages = cache_all_sources(cache_dir=args.cache_dir, force=args.force)
    print(f"Cached {len(pages)} checklist pages in {args.cache_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

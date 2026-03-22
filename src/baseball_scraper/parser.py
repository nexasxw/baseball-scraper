from __future__ import annotations

import json
import re
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from baseball_scraper.cache import DEFAULT_CACHE_DIR
from baseball_scraper.records import ParsedBaseCardRecord
from baseball_scraper.sources import CHECKLIST_SOURCES, ChecklistSource, SOURCE_BY_KEY

_LIST_BLOCK_PATTERN = re.compile(r'<ul style="list-style-type:none;">(.*?)</ul>', re.S)
_LIST_ITEM_PATTERN = re.compile(r"<li>(.*?)</li>", re.S)
_TAG_PATTERN = re.compile(r"<[^>]+>")
_WHITESPACE_PATTERN = re.compile(r"\s+")


def _strip_tags(text: str) -> str:
    return _TAG_PATTERN.sub("", text)


def _clean_text(text: str) -> str:
    return _WHITESPACE_PATTERN.sub(" ", _strip_tags(text)).strip()


def _expected_base_block_count(source: ChecklistSource) -> int:
    return 2 if source.series == "Base Set" else 1


def parse_checklist_html(html: str, source: ChecklistSource) -> list[ParsedBaseCardRecord]:
    blocks = _LIST_BLOCK_PATTERN.findall(html)
    expected_blocks = _expected_base_block_count(source)
    if len(blocks) < expected_blocks:
        raise ValueError(f"expected at least {expected_blocks} checklist blocks for {source.key}")

    records: list[ParsedBaseCardRecord] = []
    for block in blocks[:expected_blocks]:
        items = _LIST_ITEM_PATTERN.findall(block)
        if not items:
            raise ValueError(f"missing checklist items for {source.key}")
        for item in items:
            text = _clean_text(item)
            if not text:
                raise ValueError(f"empty checklist item for {source.key}")
            parts = text.split(None, 1)
            if len(parts) != 2:
                raise ValueError(f"could not split card number and player name for {source.key}: {text!r}")
            card_number, player_name_raw = parts
            records.append(
                ParsedBaseCardRecord(
                    set_name=source.label,
                    season=source.season,
                    series=source.series,
                    card_number=card_number,
                    player_name_raw=player_name_raw,
                    source_key=source.key,
                    source_url=source.url,
                )
            )
    return records


def parse_cached_checklists(cache_dir: Path | str = DEFAULT_CACHE_DIR) -> list[ParsedBaseCardRecord]:
    cache_dir = Path(cache_dir)
    records: list[ParsedBaseCardRecord] = []
    for source in CHECKLIST_SOURCES:
        cache_path = cache_dir / source.cache_filename
        if not cache_path.exists():
            raise FileNotFoundError(cache_path)
        records.extend(parse_checklist_html(cache_path.read_text(encoding="utf-8"), source))
    return records


def write_parsed_jsonl(records: Iterable[ParsedBaseCardRecord], output_path: Path | str) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(asdict(record), ensure_ascii=False))
            handle.write("\n")


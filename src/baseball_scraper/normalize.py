from __future__ import annotations

import html
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from baseball_scraper.cache import DEFAULT_CACHE_DIR
from baseball_scraper.records import ParsedBaseCardRecord
from baseball_scraper.sources import CHECKLIST_SOURCES

_TAG_PATTERN = re.compile(r"<[^>]+>")
_WHITESPACE_PATTERN = re.compile(r"\s+")


@dataclass(frozen=True, slots=True)
class NormalizedBaseCardRecord:
    set_name: str
    season: int
    series: str
    card_number: str
    player_name_raw: str
    player_name: str
    source_key: str
    source_url: str


def normalize_player_name(text: str) -> str:
    text = html.unescape(text)
    text = _TAG_PATTERN.sub("", text)
    text = _WHITESPACE_PATTERN.sub(" ", text).strip()
    return text


def normalize_record(record: ParsedBaseCardRecord) -> NormalizedBaseCardRecord:
    return NormalizedBaseCardRecord(
        set_name=record.set_name,
        season=record.season,
        series=record.series,
        card_number=record.card_number,
        player_name_raw=record.player_name_raw,
        player_name=normalize_player_name(record.player_name_raw),
        source_key=record.source_key,
        source_url=record.source_url,
    )


def normalize_records(records: Iterable[ParsedBaseCardRecord]) -> list[NormalizedBaseCardRecord]:
    return [normalize_record(record) for record in records]


def write_normalized_jsonl(records: Iterable[NormalizedBaseCardRecord], output_path: Path | str) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(asdict(record), ensure_ascii=False))
            handle.write("\n")


def build_normalized_records(cache_dir: Path | str = DEFAULT_CACHE_DIR) -> list[NormalizedBaseCardRecord]:
    from baseball_scraper.parser import parse_cached_checklists

    return normalize_records(parse_cached_checklists(cache_dir))


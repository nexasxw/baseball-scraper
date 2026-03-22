from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path

from .records import ParsedBaseCardRecord
from .sources import CHECKLIST_SOURCES, ChecklistSource, cache_path

BASE_CARD_RE = re.compile(r"^\d+$")
LIST_BLOCK_RE = re.compile(r'<ul style="list-style-type:none;">(.*?)</ul>', re.S)
LIST_ITEM_RE = re.compile(r"<li>(.*?)</li>", re.S)
TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")


class _ChecklistRowParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._in_tr = False
        self._in_anchor = False
        self._current_anchor_text: list[str] = []
        self.rows: list[list[str]] = []
        self._row_anchors: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[override]
        if tag == "tr":
            self._in_tr = True
            self._row_anchors = []
        elif self._in_tr and tag == "a":
            self._in_anchor = True
            self._current_anchor_text = []

    def handle_data(self, data: str) -> None:  # type: ignore[override]
        if self._in_anchor:
            self._current_anchor_text.append(data)

    def handle_endtag(self, tag: str) -> None:  # type: ignore[override]
        if tag == "a" and self._in_anchor:
            text = "".join(self._current_anchor_text).strip()
            self._row_anchors.append(text)
            self._current_anchor_text = []
            self._in_anchor = False
        elif tag == "tr" and self._in_tr:
            if self._row_anchors:
                self.rows.append(self._row_anchors[:])
            self._row_anchors = []
            self._in_tr = False


def _extract_card_and_player(anchor_texts: list[str]) -> tuple[str, str] | None:
    for index, text in enumerate(anchor_texts):
        if BASE_CARD_RE.match(text):
            for candidate in anchor_texts[index + 1 :]:
                cleaned = candidate.strip()
                if cleaned:
                    return text, cleaned
            return None
    return None


def _parse_table_rows(html_text: str, source: ChecklistSource) -> list[ParsedBaseCardRecord]:
    parser = _ChecklistRowParser()
    parser.feed(html_text)

    records: list[ParsedBaseCardRecord] = []
    for anchor_texts in parser.rows:
        extracted = _extract_card_and_player(anchor_texts)
        if extracted is None:
            continue
        card_number, player_name_raw = extracted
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


def _strip_tags(text: str) -> str:
    return TAG_RE.sub("", text)


def _parse_list_blocks(html_text: str, source: ChecklistSource) -> list[ParsedBaseCardRecord]:
    blocks = LIST_BLOCK_RE.findall(html_text)
    if not blocks:
        raise ValueError(f"missing checklist block for {source.key}")

    expected_blocks = 2 if source.series == "Base Set" else 1
    selected_blocks = blocks[:expected_blocks] if len(blocks) >= expected_blocks else blocks

    records: list[ParsedBaseCardRecord] = []
    for block in selected_blocks:
        items = LIST_ITEM_RE.findall(block)
        if not items:
            raise ValueError(f"missing checklist items for {source.key}")
        for item in items:
            text = WHITESPACE_RE.sub(" ", _strip_tags(item)).strip()
            if not text:
                raise ValueError(f"empty checklist item for {source.key}")
            parts = text.split(None, 1)
            if len(parts) != 2:
                raise ValueError(
                    f"could not split card number and player name for {source.key}: {text!r}"
                )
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


def parse_checklist_html(html_text: str, source: ChecklistSource) -> list[ParsedBaseCardRecord]:
    if "<ul style=\"list-style-type:none;\">" in html_text:
        records = _parse_list_blocks(html_text, source)
    else:
        records = _parse_table_rows(html_text, source)

    if not records:
        raise ValueError(f"No checklist records parsed for {source.key}")
    return records


def load_parsed_records_from_cache(cache_dir: Path) -> list[ParsedBaseCardRecord]:
    records: list[ParsedBaseCardRecord] = []
    for source in CHECKLIST_SOURCES:
        html_text = cache_path(cache_dir, source).read_text(encoding="utf-8")
        records.extend(parse_checklist_html(html_text, source))
    return records


def write_parsed_jsonl(records: list[ParsedBaseCardRecord], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(
                json.dumps(
                    {
                        "card_number": record.card_number,
                        "player_name_raw": record.player_name_raw,
                        "season": record.season,
                        "series": record.series,
                        "set_name": record.set_name,
                        "source_key": record.source_key,
                        "source_url": record.source_url,
                    },
                    sort_keys=True,
                )
            )
            handle.write("\n")


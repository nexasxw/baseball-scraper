from __future__ import annotations

import json
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

from .records import ParsedBaseCardRecord
from .sources import CHECKLIST_SOURCES, ChecklistSource, cache_path

CHECKLIST_SECTION_RE = re.compile(
    r'<h1 id="Checklist">Checklist</h1>(.*?)(?:<div class="mw-heading mw-heading3"><h3 id="Gimmicks">Gimmicks</h3></div>|$)',
    re.DOTALL,
)
LIST_BLOCK_RE = re.compile(r'<ul style="list-style-type:none;">(.*?)</ul>', re.DOTALL)
LIST_ITEM_RE = re.compile(r"<li[^>]*>(.*?)</li>", re.DOTALL)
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


def _strip_tags(text: str) -> str:
    return TAG_RE.sub("", text)


def _parse_table_rows(html_text: str, source: ChecklistSource) -> list[ParsedBaseCardRecord]:
    parser = _ChecklistRowParser()
    parser.feed(html_text)

    records: list[ParsedBaseCardRecord] = []
    for anchor_texts in parser.rows:
        if not anchor_texts:
            continue
        card_number = next((text for text in anchor_texts if text.strip()), "")
        if not card_number:
            continue
        try:
            start_index = anchor_texts.index(card_number) + 1
        except ValueError:
            continue
        player_name_raw = next(
            (candidate.strip() for candidate in anchor_texts[start_index:] if candidate.strip()),
            None,
        )
        if player_name_raw is None:
            continue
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


def _parse_list_section(html_text: str, source: ChecklistSource) -> list[ParsedBaseCardRecord]:
    section_match = CHECKLIST_SECTION_RE.search(html_text)
    if section_match is None:
        raise ValueError(f"missing checklist block for {source.key}")

    blocks = LIST_BLOCK_RE.findall(section_match.group(1))
    if not blocks:
        raise ValueError(f"missing checklist items for {source.key}")

    expected_blocks = 2 if source.series == "Base Set" else 1
    selected_blocks = blocks[: min(expected_blocks, len(blocks))]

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
    if 'id="Checklist"' in html_text:
        records = _parse_list_section(html_text, source)
    else:
        records = _parse_table_rows(html_text, source)

    if not records:
        raise ValueError(f"No checklist records parsed for {source.key}")
    return records


def parse_cached_checklists(cache_dir: Path | str) -> list[ParsedBaseCardRecord]:
    cache_dir = Path(cache_dir)
    records: list[ParsedBaseCardRecord] = []
    for source in CHECKLIST_SOURCES:
        html_text = cache_path(cache_dir, source).read_text(encoding="utf-8")
        records.extend(parse_checklist_html(html_text, source))
    return records


def load_parsed_records_from_cache(cache_dir: Path | str) -> list[ParsedBaseCardRecord]:
    return parse_cached_checklists(cache_dir)


def write_parsed_jsonl(records: list[ParsedBaseCardRecord], output_path: Path | str) -> None:
    output_path = Path(output_path)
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
                    ensure_ascii=False,
                    sort_keys=True,
                )
            )
            handle.write("\n")

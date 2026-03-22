from __future__ import annotations

from dataclasses import dataclass

from baseball_scraper.normalize import NormalizedBaseCardRecord

PARALLEL_LABELS: tuple[str, ...] = (
    "Platinum 1/1",
    "Printing Plate (Cyan) 1/1",
    "Printing Plate (Magenta) 1/1",
    "Printing Plate (Yellow) 1/1",
    "Printing Plate (Black) 1/1",
)


@dataclass(frozen=True, slots=True)
class ExpandedBaseCardRow:
    set_name: str
    season: int
    series: str
    card_number: str
    player_name_raw: str
    player_name: str
    source_key: str
    source_url: str
    parallel_index: int
    parallel_label: str


def expand_base_card_record(record: NormalizedBaseCardRecord) -> list[ExpandedBaseCardRow]:
    return [
        ExpandedBaseCardRow(
            set_name=record.set_name,
            season=record.season,
            series=record.series,
            card_number=record.card_number,
            player_name_raw=record.player_name_raw,
            player_name=record.player_name,
            source_key=record.source_key,
            source_url=record.source_url,
            parallel_index=index,
            parallel_label=label,
        )
        for index, label in enumerate(PARALLEL_LABELS, start=1)
    ]


__all__ = ["ExpandedBaseCardRow", "PARALLEL_LABELS", "expand_base_card_record"]

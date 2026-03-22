from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ParsedBaseCardRecord:
    set_name: str
    season: int
    series: str
    card_number: str
    player_name_raw: str
    source_key: str
    source_url: str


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

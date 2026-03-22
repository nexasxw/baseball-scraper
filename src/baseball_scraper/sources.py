from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ChecklistSource:
    key: str
    label: str
    season: int
    series: str
    url: str
    cache_filename: str


CHECKLIST_SOURCES: tuple[ChecklistSource, ...] = (
    ChecklistSource(
        key="2022_topps",
        label="2022 Topps Baseball",
        season=2022,
        series="Base Set",
        url="https://baseballcardpedia.com/index.php/2022_Topps",
        cache_filename="2022_topps.html",
    ),
    ChecklistSource(
        key="2022_topps_update",
        label="2022 Topps Update Series",
        season=2022,
        series="Update Series",
        url="https://baseballcardpedia.com/index.php/2022_Topps_Update",
        cache_filename="2022_topps_update.html",
    ),
    ChecklistSource(
        key="2023_topps",
        label="2023 Topps Baseball",
        season=2023,
        series="Base Set",
        url="https://baseballcardpedia.com/index.php/2023_Topps",
        cache_filename="2023_topps.html",
    ),
    ChecklistSource(
        key="2023_topps_update",
        label="2023 Topps Update Series",
        season=2023,
        series="Update Series",
        url="https://baseballcardpedia.com/index.php/2023_Topps_Update",
        cache_filename="2023_topps_update.html",
    ),
    ChecklistSource(
        key="2024_topps",
        label="2024 Topps Baseball",
        season=2024,
        series="Base Set",
        url="https://baseballcardpedia.com/index.php/2024_Topps",
        cache_filename="2024_topps.html",
    ),
    ChecklistSource(
        key="2024_topps_update",
        label="2024 Topps Update Series",
        season=2024,
        series="Update Series",
        url="https://baseballcardpedia.com/index.php/2024_Topps_Update",
        cache_filename="2024_topps_update.html",
    ),
)


SOURCE_BY_KEY = {source.key: source for source in CHECKLIST_SOURCES}


def cache_path(cache_dir: Path, source: ChecklistSource) -> Path:
    return cache_dir / source.cache_filename

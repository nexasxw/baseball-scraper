from __future__ import annotations

import hashlib
import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import requests

from .sources import CHECKLIST_SOURCES, ChecklistSource, cache_path

DEFAULT_CACHE_DIR = Path("data/raw/checklists")
MANIFEST_FILENAME = "manifest.json"
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


@dataclass(frozen=True, slots=True)
class CachedChecklistPage:
    source_key: str
    url: str
    cache_path: str
    fetched_at: str
    sha256: str


def manifest_path(cache_dir: Path = DEFAULT_CACHE_DIR) -> Path:
    return cache_dir / MANIFEST_FILENAME


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(path.suffix + ".tmp")
    temp_path.write_text(text, encoding="utf-8")
    os.replace(temp_path, path)


def _default_fetch_html(url: str) -> str:
    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=30)
    response.raise_for_status()
    return response.text


def load_manifest(cache_dir: Path = DEFAULT_CACHE_DIR) -> dict[str, object]:
    path = manifest_path(cache_dir)
    if not path.exists():
        return {"version": 1, "generated_at": None, "sources": []}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if "sources" not in manifest and "pages" in manifest:
        manifest = {
            "version": manifest.get("version", 1),
            "generated_at": manifest.get("generated_at"),
            "sources": manifest.get("pages", []),
        }
    return manifest


def write_manifest(
    pages: list[CachedChecklistPage],
    cache_dir: Path = DEFAULT_CACHE_DIR,
) -> None:
    payload = {
        "version": 1,
        "generated_at": _utc_now_iso(),
        "sources": [asdict(page) for page in pages],
    }
    _atomic_write_text(manifest_path(cache_dir), json.dumps(payload, indent=2, sort_keys=True))


def cache_source_page(
    source: ChecklistSource,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    fetch_html: Callable[[str], str] | None = None,
    force: bool = False,
) -> CachedChecklistPage:
    page_path = cache_path(cache_dir, source)
    manifest = load_manifest(cache_dir)
    existing_page = None
    for entry in manifest.get("sources", []) or manifest.get("pages", []):
        if entry.get("source_key") == source.key:
            existing_page = CachedChecklistPage(
                source_key=entry["source_key"],
                url=entry["url"],
                cache_path=entry["cache_path"],
                fetched_at=entry["fetched_at"],
                sha256=entry["sha256"],
            )
            break

    if page_path.exists() and not force:
        if existing_page is not None:
            return existing_page
        content = page_path.read_text(encoding="utf-8")
        return CachedChecklistPage(
            source_key=source.key,
            url=source.url,
            cache_path=str(page_path),
            fetched_at=_utc_now_iso(),
            sha256=_sha256_text(content),
        )

    fetcher = fetch_html or _default_fetch_html
    content = fetcher(source.url)
    _atomic_write_text(page_path, content)
    return CachedChecklistPage(
        source_key=source.key,
        url=source.url,
        cache_path=str(page_path),
        fetched_at=_utc_now_iso(),
        sha256=_sha256_text(content),
    )


def cache_all_sources(
    cache_dir: Path = DEFAULT_CACHE_DIR,
    fetch_html: Callable[[str], str] | None = None,
    force: bool = False,
) -> list[CachedChecklistPage]:
    pages = [
        cache_source_page(source, cache_dir=cache_dir, fetch_html=fetch_html, force=force)
        for source in CHECKLIST_SOURCES
    ]
    write_manifest(pages, cache_dir=cache_dir)
    return pages

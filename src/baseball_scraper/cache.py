from __future__ import annotations

import hashlib
import json
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable

import requests

from baseball_scraper.sources import CHECKLIST_SOURCES, ChecklistSource

DEFAULT_CACHE_DIR = Path("data/raw/checklists")
MANIFEST_FILENAME = "manifest.json"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"


@dataclass(frozen=True, slots=True)
class CachedChecklistPage:
    source_key: str
    url: str
    cache_path: str
    fetched_at: str
    sha256: str


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        delete=False,
        dir=str(path.parent),
        prefix=f"{path.name}.",
        suffix=".tmp",
    ) as handle:
        handle.write(text)
        tmp_path = Path(handle.name)
    tmp_path.replace(path)


def _load_manifest(manifest_path: Path) -> dict | None:
    if not manifest_path.exists():
        return None
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def _write_manifest(manifest_path: Path, pages: list[CachedChecklistPage], generated_at: str) -> None:
    payload = {
        "generated_at": generated_at,
        "pages": [asdict(page) for page in pages],
    }
    _atomic_write_text(manifest_path, json.dumps(payload, indent=2, sort_keys=False) + "\n")


def _default_fetcher(source: ChecklistSource) -> str:
    response = requests.get(source.url, headers={"User-Agent": USER_AGENT}, timeout=60)
    response.raise_for_status()
    return response.text


def _manifest_pages(manifest: dict | None) -> list[CachedChecklistPage]:
    if not manifest:
        return []
    pages = []
    for entry in manifest.get("pages", []):
        pages.append(
            CachedChecklistPage(
                source_key=entry["source_key"],
                url=entry["url"],
                cache_path=entry["cache_path"],
                fetched_at=entry["fetched_at"],
                sha256=entry["sha256"],
            )
        )
    return pages


def fetch_and_cache_checklists(
    cache_dir: Path | str = DEFAULT_CACHE_DIR,
    sources: Iterable[ChecklistSource] = CHECKLIST_SOURCES,
    fetcher: Callable[[ChecklistSource], str] | None = None,
) -> list[CachedChecklistPage]:
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = cache_dir / MANIFEST_FILENAME
    existing_manifest = _load_manifest(manifest_path)
    existing_pages = {page.source_key: page for page in _manifest_pages(existing_manifest)}

    fetch = fetcher or _default_fetcher
    pages: list[CachedChecklistPage] = []
    manifest_dirty = existing_manifest is None

    for source in sources:
        cache_path = cache_dir / source.cache_filename
        if cache_path.exists():
            html = cache_path.read_text(encoding="utf-8")
            sha256 = _sha256_text(html)
            existing = existing_pages.get(source.key)
            if existing and existing.cache_path == source.cache_filename and existing.sha256 == sha256:
                pages.append(existing)
                continue

            pages.append(
                CachedChecklistPage(
                    source_key=source.key,
                    url=source.url,
                    cache_path=source.cache_filename,
                    fetched_at=(existing.fetched_at if existing else _utc_now()),
                    sha256=sha256,
                )
            )
            manifest_dirty = True
            continue

        html = fetch(source)
        if isinstance(html, bytes):
            html = html.decode("utf-8")
        _atomic_write_text(cache_path, html)
        pages.append(
            CachedChecklistPage(
                source_key=source.key,
                url=source.url,
                cache_path=source.cache_filename,
                fetched_at=_utc_now(),
                sha256=_sha256_text(html),
            )
        )
        manifest_dirty = True

    if existing_manifest:
        expected = [asdict(page) for page in pages]
        if existing_manifest.get("pages") != expected:
            manifest_dirty = True
        elif not manifest_dirty:
            return pages

    if manifest_dirty:
        generated_at = existing_manifest.get("generated_at") if existing_manifest else _utc_now()
        _write_manifest(manifest_path, pages, generated_at=generated_at)

    return pages


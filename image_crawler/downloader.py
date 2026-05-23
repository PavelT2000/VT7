"""Download images to local filesystem."""

from __future__ import annotations

import re
from pathlib import Path

import requests

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


def safe_filename(url: str, index: int) -> str:
    name = url.rstrip("/").split("/")[-1]
    name = re.sub(r"[^\w.\-]", "_", name)
    if not name:
        name = f"image_{index}.jpg"
    return f"{index:04d}_{name}"


def download_images(
    session: requests.Session,
    urls: list[str],
    album_dir: Path,
    max_count: int | None = None,
) -> int:
    album_dir.mkdir(parents=True, exist_ok=True)
    downloaded = 0

    for i, url in enumerate(urls):
        if max_count is not None and downloaded >= max_count:
            break
        filename = safe_filename(url, i)
        dest = album_dir / filename
        if dest.exists():
            continue
        try:
            resp = session.get(url, timeout=30)
            resp.raise_for_status()
            dest.write_bytes(resp.content)
            downloaded += 1
            print(f"  saved: {dest.name}")
        except requests.RequestException as exc:
            print(f"  error: {url} -> {exc}")

    return downloaded


def create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    return session

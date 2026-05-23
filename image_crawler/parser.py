"""HTML parsing helpers for WallpaperCave."""

from __future__ import annotations

import re
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

BASE_HOST = "wallpapercave.com"
ALBUM_SUFFIX = "-wallpapers"
SKIP_PATH_PREFIXES = (
    "/categories",
    "/signup",
    "/signin",
    "/upload",
    "/latest-uploads",
    "/search",
    "/about",
    "/contact",
    "/privacy",
    "/terms",
)


def is_wallpapercave_url(url: str) -> bool:
    parsed = urlparse(url)
    return BASE_HOST in (parsed.netloc or "")


def is_category_page(url: str) -> bool:
    path = urlparse(url).path
    return path.startswith("/categories/")


def album_slug_from_url(url: str) -> str:
    path = urlparse(url).path.strip("/")
    return path.split("/")[-1] if path else "unknown"


def extract_album_links(html: str, base_url: str) -> list[str]:
    """Collect album URLs from a category listing page."""
    soup = BeautifulSoup(html, "lxml")
    seen: set[str] = set()
    result: list[str] = []

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue
        full = urljoin(base_url, href)
        if not is_wallpapercave_url(full):
            continue
        path = urlparse(full).path
        if any(path.startswith(p) for p in SKIP_PATH_PREFIXES):
            continue
        if not path.endswith(ALBUM_SUFFIX):
            continue
        if full in seen:
            continue
        seen.add(full)
        result.append(full)

    return result


def thumb_to_full(url: str) -> str:
    """Convert thumbnail URL (/wpt/) to full-size (/wp/) when possible."""
    if "/wpt/" in url:
        return url.replace("/wpt/", "/wp/", 1)
    return url


def extract_image_urls(html: str, base_url: str) -> list[str]:
    """Collect wallpaper image URLs from an album page."""
    soup = BeautifulSoup(html, "lxml")
    seen: set[str] = set()
    result: list[str] = []

    def add(raw: str) -> None:
        if not raw or raw.startswith("data:"):
            return
        full = urljoin(base_url, raw)
        if BASE_HOST not in urlparse(full).netloc:
            return
        if not re.search(r"/wp[t]?/", full):
            return
        full = thumb_to_full(full.split("?")[0])
        if full in seen:
            return
        seen.add(full)
        result.append(full)

    for img in soup.find_all("img", src=True):
        add(img["src"])

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if re.search(r"/wp[t]?/", href):
            add(href)

    return result

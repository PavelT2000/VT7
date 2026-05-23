"""Crawl WallpaperCave category and album pages."""

from __future__ import annotations

import time
from pathlib import Path
from urllib.parse import urlparse

import requests

from .downloader import create_session, download_images
from .parser import (
    album_slug_from_url,
    extract_album_links,
    extract_image_urls,
    is_category_page,
    is_wallpapercave_url,
)

REQUEST_DELAY = 0.7


class WallpaperCaveCrawler:
    def __init__(
        self,
        output_dir: Path,
        max_albums: int | None = None,
        max_per_album: int | None = None,
        delay: float = REQUEST_DELAY,
    ) -> None:
        self.output_dir = output_dir
        self.max_albums = max_albums
        self.max_per_album = max_per_album
        self.delay = delay
        self.session = create_session()
        self.total_images = 0
        self.total_albums = 0

    def fetch(self, url: str) -> str:
        time.sleep(self.delay)
        resp = self.session.get(url, timeout=30)
        resp.raise_for_status()
        return resp.text

    def crawl_album(self, album_url: str) -> int:
        slug = album_slug_from_url(album_url)
        print(f"\nAlbum: {slug}")
        html = self.fetch(album_url)
        image_urls = extract_image_urls(html, album_url)
        if not image_urls:
            print("  no images found")
            return 0
        album_dir = self.output_dir / slug
        count = download_images(
            self.session,
            image_urls,
            album_dir,
            max_count=self.max_per_album,
        )
        self.total_images += count
        self.total_albums += 1
        return count

    def crawl_category(self, category_url: str) -> None:
        print(f"Category: {category_url}")
        html = self.fetch(category_url)
        albums = extract_album_links(html, category_url)
        print(f"Found {len(albums)} album(s)")
        if self.max_albums is not None:
            albums = albums[: self.max_albums]
        for album_url in albums:
            self.crawl_album(album_url)

    def run(self, start_url: str) -> None:
        if not is_wallpapercave_url(start_url):
            raise ValueError("URL must belong to wallpapercave.com")

        self.output_dir.mkdir(parents=True, exist_ok=True)

        if is_category_page(start_url):
            self.crawl_category(start_url)
        else:
            path = urlparse(start_url).path
            if path.endswith("-wallpapers"):
                self.crawl_album(start_url)
            else:
                raise ValueError(
                    "URL must be a category (/categories/...) or album (*-wallpapers)"
                )

        print(
            f"\nDone: {self.total_albums} album(s), "
            f"{self.total_images} image(s) -> {self.output_dir.resolve()}"
        )

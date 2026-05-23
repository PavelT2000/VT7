"""CLI entry point for WallpaperCave image crawler."""

from __future__ import annotations

import argparse
from pathlib import Path

from .crawler import WallpaperCaveCrawler


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download wallpapers from WallpaperCave (category + albums)."
    )
    parser.add_argument("url", help="Category or album URL on wallpapercave.com")
    parser.add_argument("output_dir", help="Local directory for downloaded images")
    parser.add_argument(
        "--max-albums",
        type=int,
        default=None,
        help="Limit number of albums to process (category mode)",
    )
    parser.add_argument(
        "--max-per-album",
        type=int,
        default=None,
        help="Limit images per album",
    )
    args = parser.parse_args()

    crawler = WallpaperCaveCrawler(
        output_dir=Path(args.output_dir),
        max_albums=args.max_albums,
        max_per_album=args.max_per_album,
    )
    crawler.run(args.url)


if __name__ == "__main__":
    main()

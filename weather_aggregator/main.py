"""CLI entry point for weather aggregator."""

from __future__ import annotations

import argparse

from .aggregator import aggregate_tomorrow, format_report
from .geocode import geocode_city


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Aggregate tomorrow's temperature from 5 weather sources."
    )
    parser.add_argument("city", help='City name, e.g. "Москва" or "Minsk"')
    parser.add_argument(
        "--lang",
        default="ru",
        help="Language for geocoding (default: ru)",
    )
    args = parser.parse_args()

    print(f"Geocoding: {args.city}")
    city = geocode_city(args.city, lang=args.lang)
    print(f"  -> {city.display_name} ({city.lat:.4f}, {city.lon:.4f})")

    print("\nFetching forecasts...")
    results, tomorrow = aggregate_tomorrow(city)
    print(format_report(city, results, tomorrow))


if __name__ == "__main__":
    main()

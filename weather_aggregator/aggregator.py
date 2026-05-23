"""Aggregate tomorrow's forecast from multiple sources."""

from __future__ import annotations

from datetime import date, timedelta

import requests

from .sources import ALL_SOURCES
from .sources.base import CityInfo, WeatherResult

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


def create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    return session


def aggregate_tomorrow(city: CityInfo) -> tuple[list[WeatherResult], date]:
    tomorrow = date.today() + timedelta(days=1)
    session = create_session()
    results: list[WeatherResult] = []

    for source in ALL_SOURCES:
        print(f"  querying {source.name}...")
        result = source.fetch_tomorrow(city, session)
        results.append(result)

    return results, tomorrow


def average_temperature(results: list[WeatherResult]) -> float | None:
    values = [r.temperature_c for r in results if r.ok and r.temperature_c is not None]
    if not values:
        return None
    return sum(values) / len(values)


def format_report(
    city: CityInfo, results: list[WeatherResult], tomorrow: date
) -> str:
    lines = [
        "",
        f"City: {city.display_name}",
        f"Tomorrow: {tomorrow.isoformat()}",
        "",
        f"{'Source':<20} {'Temp (C)':>10}  Note",
        "-" * 50,
    ]
    for r in results:
        temp_str = f"{r.temperature_c:.1f}" if r.ok else "N/A"
        note = "" if r.ok else (r.error or "failed")
        lines.append(f"{r.source:<20} {temp_str:>10}  {note}")

    avg = average_temperature(results)
    ok_count = sum(1 for r in results if r.ok)
    lines.append("-" * 50)
    if avg is not None:
        lines.append(f"{'AVERAGE':<20} {avg:>10.1f}  ({ok_count}/{len(results)} sources)")
    else:
        lines.append("AVERAGE: N/A (no successful sources)")

    if ok_count < len(results):
        lines.append(
            f"\nWarning: only {ok_count} of {len(results)} sources returned data."
        )
    if ok_count < 5:
        lines.append("Requirement: at least 5 sources — not all succeeded.")

    return "\n".join(lines)

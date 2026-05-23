"""Bright Sky API (German DWD data) — brightsky.dev."""

from __future__ import annotations

from datetime import date, timedelta

import requests

from .base import CityInfo, WeatherResult, WeatherSource


class BrightskySource(WeatherSource):
    name = "brightsky.dev"

    def fetch_tomorrow(self, city: CityInfo, session: requests.Session) -> WeatherResult:
        try:
            tomorrow = (date.today() + timedelta(days=1)).isoformat()
            url = "https://api.brightsky.dev/weather"
            params = {
                "lat": city.lat,
                "lon": city.lon,
                "date": tomorrow,
                "last_date": tomorrow,
            }
            resp = session.get(url, params=params, timeout=20)
            resp.raise_for_status()
            records = resp.json().get("weather", [])
            temps = [
                float(r["temperature"])
                for r in records
                if r.get("temperature") is not None
            ]
            if not temps:
                return WeatherResult(self.name, None, "no tomorrow data")
            return WeatherResult(self.name, sum(temps) / len(temps))
        except Exception as exc:
            return WeatherResult(self.name, None, str(exc))

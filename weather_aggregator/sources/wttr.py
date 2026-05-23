"""wttr.in weather source."""

from __future__ import annotations

import requests

from .base import CityInfo, WeatherResult, WeatherSource


class WttrSource(WeatherSource):
    name = "wttr.in"

    def fetch_tomorrow(self, city: CityInfo, session: requests.Session) -> WeatherResult:
        try:
            url = f"https://wttr.in/{city.lat},{city.lon}"
            resp = session.get(url, params={"format": "j1"}, timeout=20)
            resp.raise_for_status()
            data = resp.json()
            days = data.get("weather", [])
            if len(days) < 2:
                return WeatherResult(self.name, None, "no tomorrow data")
            tomorrow = days[1]
            avg = tomorrow.get("avgtempC")
            if avg is not None:
                return WeatherResult(self.name, float(avg))
            max_t = tomorrow.get("maxtempC")
            min_t = tomorrow.get("mintempC")
            if max_t is not None and min_t is not None:
                return WeatherResult(
                    self.name, (float(max_t) + float(min_t)) / 2
                )
            return WeatherResult(self.name, None, "temperature not found")
        except Exception as exc:
            return WeatherResult(self.name, None, str(exc))

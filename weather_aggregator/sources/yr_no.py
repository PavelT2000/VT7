"""Yr.no (MET Norway) weather source via api.met.no."""

from __future__ import annotations

from datetime import date, timedelta

import requests

from .base import CityInfo, WeatherResult, WeatherSource


class YrNoSource(WeatherSource):
    name = "yr.no"

    def fetch_tomorrow(self, city: CityInfo, session: requests.Session) -> WeatherResult:
        try:
            url = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
            headers = {
                "User-Agent": "Lab7WeatherAggregator/1.0 (educational university lab)"
            }
            resp = session.get(
                url,
                params={"lat": city.lat, "lon": city.lon},
                headers=headers,
                timeout=20,
            )
            resp.raise_for_status()
            timeseries = resp.json()["properties"]["timeseries"]
            tomorrow = (date.today() + timedelta(days=1)).isoformat()
            temps: list[float] = []
            for entry in timeseries:
                if not entry["time"].startswith(tomorrow):
                    continue
                details = entry["data"]["instant"]["details"]
                temp = details.get("air_temperature")
                if temp is not None:
                    temps.append(float(temp))
            if not temps:
                return WeatherResult(self.name, None, "no tomorrow data")
            return WeatherResult(self.name, sum(temps) / len(temps))
        except Exception as exc:
            return WeatherResult(self.name, None, str(exc))

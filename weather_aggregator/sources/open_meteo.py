"""Open-Meteo API weather source."""

from __future__ import annotations

import requests

from .base import CityInfo, WeatherResult, WeatherSource


class OpenMeteoSource(WeatherSource):
    name = "open-meteo.com"

    def fetch_tomorrow(self, city: CityInfo, session: requests.Session) -> WeatherResult:
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": city.lat,
                "longitude": city.lon,
                "daily": "temperature_2m_max,temperature_2m_min",
                "timezone": "auto",
                "forecast_days": 3,
            }
            resp = session.get(url, params=params, timeout=20)
            resp.raise_for_status()
            daily = resp.json().get("daily", {})
            max_list = daily.get("temperature_2m_max", [])
            min_list = daily.get("temperature_2m_min", [])
            if len(max_list) < 2 or len(min_list) < 2:
                return WeatherResult(self.name, None, "no tomorrow data")
            temp = (float(max_list[1]) + float(min_list[1])) / 2
            return WeatherResult(self.name, temp)
        except Exception as exc:
            return WeatherResult(self.name, None, str(exc))

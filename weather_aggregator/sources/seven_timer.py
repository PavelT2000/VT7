"""7timer.info weather source."""

from __future__ import annotations

from datetime import date, timedelta

import requests

from .base import CityInfo, WeatherResult, WeatherSource


class SevenTimerSource(WeatherSource):
    name = "7timer.info"

    def fetch_tomorrow(self, city: CityInfo, session: requests.Session) -> WeatherResult:
        try:
            url = "https://www.7timer.info/bin/api.pl"
            params = {
                "lon": city.lon,
                "lat": city.lat,
                "product": "civillight",
                "output": "json",
                "unit": "metric",
            }
            resp = session.get(url, params=params, timeout=20)
            resp.raise_for_status()
            data = resp.json()
            tomorrow_key = int(
                (date.today() + timedelta(days=1)).strftime("%Y%m%d")
            )
            for item in data.get("dataseries", []):
                if int(item.get("date", 0)) == tomorrow_key:
                    temp = item.get("temp2m", {})
                    if isinstance(temp, dict):
                        max_t = temp.get("max")
                        min_t = temp.get("min")
                        if max_t is not None and min_t is not None:
                            return WeatherResult(
                                self.name, (float(max_t) + float(min_t)) / 2
                            )
                    return WeatherResult(self.name, None, "temperature not found")
            return WeatherResult(self.name, None, "no tomorrow data")
        except Exception as exc:
            return WeatherResult(self.name, None, str(exc))

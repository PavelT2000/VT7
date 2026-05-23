"""meteoblue.com weather source."""

from __future__ import annotations

import re

import requests
from bs4 import BeautifulSoup

from .base import CityInfo, WeatherResult, WeatherSource


class MeteoblueSource(WeatherSource):
    name = "meteoblue.com"

    def fetch_tomorrow(self, city: CityInfo, session: requests.Session) -> WeatherResult:
        try:
            url = "https://www.meteoblue.com/en/weather/week/index"
            params = {"lat": city.lat, "lon": city.lon}
            resp = session.get(url, params=params, timeout=25)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "lxml")

            # Daily temperatures listed as "20 °C" in week overview
            temps = [
                float(m)
                for m in re.findall(r"(\d{1,2})\s*°C", resp.text)
                if 0 < int(m) < 45
            ]
            if len(temps) >= 2:
                # Index 0 = today, 1-2 = tomorrow high/low pair
                if len(temps) >= 4:
                    return WeatherResult(self.name, (temps[2] + temps[3]) / 2)
                return WeatherResult(self.name, temps[1])

            for row in soup.select("tr, .day"):
                if "tomorrow" in row.get_text(strip=True).lower():
                    nums = [
                        float(n)
                        for n in re.findall(r"(\d{1,2})", row.get_text())
                        if 0 < int(n) < 45
                    ]
                    if nums:
                        return WeatherResult(self.name, sum(nums) / len(nums))

            return WeatherResult(self.name, None, "temperature not found")
        except Exception as exc:
            return WeatherResult(self.name, None, str(exc))

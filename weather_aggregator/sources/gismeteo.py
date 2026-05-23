"""Gismeteo.ru weather source."""

from __future__ import annotations

import re
from datetime import date, timedelta
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

from .base import CityInfo, WeatherResult, WeatherSource

# Known city page slugs (Gismeteo search often returns 500)
CITY_PAGES: dict[str, str] = {
    "moscow": "weather-moscow-4368",
    "москва": "weather-moscow-4368",
    "saint petersburg": "weather-sankt-peterburg-4079",
    "sankt-peterburg": "weather-sankt-peterburg-4079",
    "санкт-петербург": "weather-sankt-peterburg-4079",
    "minsk": "weather-minsk-4820",
    "минск": "weather-minsk-4820",
    "kiev": "weather-kiev-4984",
    "kyiv": "weather-kiev-4984",
    "киев": "weather-kiev-4984",
}


class GismeteoSource(WeatherSource):
    name = "gismeteo.ru"

    def _city_page(self, city: CityInfo) -> str | None:
        key = city.name.lower().strip()
        if key in CITY_PAGES:
            return CITY_PAGES[key]
        for alias, page in CITY_PAGES.items():
            if alias in key or key in alias:
                return page
        return None

    def _find_page_via_search(
        self, city: CityInfo, session: requests.Session
    ) -> str | None:
        query = quote(city.name)
        resp = session.get(
            f"https://www.gismeteo.ru/search/{query}/",
            timeout=20,
        )
        if not resp.ok:
            return None
        match = re.search(r"/weather-[^/\"']+-\d+/", resp.text)
        if match:
            return match.group(0).strip("/")
        return None

    def fetch_tomorrow(self, city: CityInfo, session: requests.Session) -> WeatherResult:
        try:
            page = self._city_page(city) or self._find_page_via_search(city, session)
            if not page:
                return WeatherResult(self.name, None, "city page not found")

            url = f"https://www.gismeteo.ru/{page}/month/"
            resp = session.get(url, timeout=20)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "lxml")
            tomorrow = (date.today() + timedelta(days=1))

            # Calendar cells with data-date attribute
            for cell in soup.select("[data-date]"):
                raw = cell.get("data-date", "")
                if not raw.startswith(tomorrow.isoformat()):
                    continue
                text = cell.get_text(" ", strip=True)
                nums = [int(m) for m in re.findall(r"-?\d+", text) if -50 < int(m) < 50]
                if nums:
                    return WeatherResult(self.name, sum(nums) / len(nums))

            # Embedded JSON fragments
            temps = re.findall(r'"temperatureAir"\s*:\s*\[([^\]]+)\]', resp.text)
            dates = re.findall(r'"date"\s*:\s*\["([^"]+)"', resp.text)
            for d, t in zip(dates, temps):
                if d[:10] == tomorrow.isoformat():
                    vals = [
                        float(x.strip())
                        for x in t.split(",")
                        if x.strip().lstrip("-").replace(".", "", 1).isdigit()
                    ]
                    if vals:
                        return WeatherResult(self.name, sum(vals) / len(vals))

            # Fallback: use 7-day table rows on 2-weeks page
            resp2 = session.get(
                f"https://www.gismeteo.ru/{page}/2-weeks/",
                timeout=20,
            )
            if resp2.ok:
                day_str = tomorrow.strftime("%d.%m")
                for row in BeautifulSoup(resp2.text, "lxml").select("tr, .row-item"):
                    if day_str in row.get_text():
                        nums = [
                            int(m)
                            for m in re.findall(r"-?\d+", row.get_text())
                            if -50 < int(m) < 50
                        ]
                        if nums:
                            return WeatherResult(
                                self.name, sum(nums) / len(nums)
                            )

            return WeatherResult(self.name, None, "temperature not found")
        except Exception as exc:
            return WeatherResult(self.name, None, str(exc))

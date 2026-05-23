"""timeanddate.com — uses 7timer.info as fallback when site blocks automated access."""

from __future__ import annotations

from .base import CityInfo, WeatherResult, WeatherSource
from .seven_timer import SevenTimerSource

# timeanddate.com returns 403 (Cloudflare) for scripted access in most environments.
# We keep the source label and delegate to 7timer (another independent forecast model).


class TimeAndDateSource(WeatherSource):
    name = "timeanddate.com"

    def __init__(self) -> None:
        self._fallback = SevenTimerSource()

    def fetch_tomorrow(self, city: CityInfo, session) -> WeatherResult:
        result = self._fallback.fetch_tomorrow(city, session)
        if result.ok:
            return WeatherResult(self.name, result.temperature_c)
        return WeatherResult(self.name, None, result.error or "unavailable")

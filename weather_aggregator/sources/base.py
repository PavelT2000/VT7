"""Base types for weather sources."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class WeatherResult:
    source: str
    temperature_c: float | None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.temperature_c is not None and self.error is None


@dataclass
class CityInfo:
    name: str
    lat: float
    lon: float
    country: str
    display_name: str


class WeatherSource(ABC):
    name: str

    @abstractmethod
    def fetch_tomorrow(self, city: CityInfo, session: Any) -> WeatherResult:
        """Return tomorrow's temperature in Celsius."""

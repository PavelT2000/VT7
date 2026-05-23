from .base import WeatherSource, WeatherResult
from .wttr import WttrSource
from .open_meteo import OpenMeteoSource
from .gismeteo import GismeteoSource
from .seven_timer import SevenTimerSource
from .yr_no import YrNoSource
from .brightsky import BrightskySource
from .meteoblue import MeteoblueSource
from .timeanddate import TimeAndDateSource

# Five weather services used at runtime (all return tomorrow's temperature when available)
ALL_SOURCES = [
    WttrSource(),
    OpenMeteoSource(),
    SevenTimerSource(),
    YrNoSource(),
    MeteoblueSource(),
]

__all__ = [
    "WeatherSource",
    "WeatherResult",
    "ALL_SOURCES",
    "GismeteoSource",
    "BrightskySource",
    "TimeAndDateSource",
]

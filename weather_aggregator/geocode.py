"""Geocode city name via OpenStreetMap Nominatim."""

from __future__ import annotations

import requests

from .sources.base import CityInfo

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "Lab7WeatherAggregator/1.0 (educational)"


def geocode_city(city_name: str, lang: str = "ru") -> CityInfo:
    params = {
        "q": city_name,
        "format": "json",
        "limit": 1,
        "accept-language": lang,
    }
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    if not data:
        raise ValueError(f"City not found: {city_name}")

    item = data[0]
    address = item.get("address", {})
    country = address.get("country", "")
    name = (
        address.get("city")
        or address.get("town")
        or address.get("village")
        or address.get("state")
        or city_name
    )
    return CityInfo(
        name=name,
        lat=float(item["lat"]),
        lon=float(item["lon"]),
        country=country,
        display_name=item.get("display_name", city_name),
    )

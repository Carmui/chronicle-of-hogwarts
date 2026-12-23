"""Odwzorowanie mapy i odległości. Bez importu Streamlita."""

from __future__ import annotations

import math
from collections.abc import Sequence

BOX = (470, 520)
PROJECTION = {"lon_min": -11.0, "lon_max": 2.0, "lat_min": 49.8, "lat_max": 59.0}
EARTH_RADIUS_KM = 6371.0


def _mercator_y(lat: float) -> float:
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


_WIDTH = math.radians(PROJECTION["lon_max"] - PROJECTION["lon_min"])
_TOP = _mercator_y(PROJECTION["lat_max"])
_HEIGHT = _TOP - _mercator_y(PROJECTION["lat_min"])
_SCALE = min(BOX[0] / _WIDTH, BOX[1] / _HEIGHT)
_OFFSET_X = (BOX[0] - _WIDTH * _SCALE) / 2
_OFFSET_Y = (BOX[1] - _HEIGHT * _SCALE) / 2


def project(lat: float, lon: float) -> tuple[float, float]:
    """Szerokość i długość (stopnie, WGS84) na punkt (x, y) w polu 470×520 px."""
    x = _OFFSET_X + math.radians(lon - PROJECTION["lon_min"]) * _SCALE
    y = _OFFSET_Y + (_TOP - _mercator_y(lat)) * _SCALE
    return x, y


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Odległość w linii prostej między punktami `(lat, lon)` w kilometrach."""
    lat_a, lon_a, lat_b, lon_b = map(math.radians, (*a, *b))
    h = (
        math.sin((lat_b - lat_a) / 2) ** 2
        + math.cos(lat_a) * math.cos(lat_b) * math.sin((lon_b - lon_a) / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(h)))


def route_km(points: Sequence[tuple[float, float]]) -> tuple[list[int], int]:
    """Odcinki trasy w pełnych km i ich suma. Suma zawsze zgadza się z odcinkami."""
    legs = [round(haversine_km(a, b)) for a, b in zip(points, points[1:])]
    return legs, sum(legs)

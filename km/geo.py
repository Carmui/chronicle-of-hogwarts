"""Odwzorowanie mapy. Bez importu Streamlita."""

from __future__ import annotations

import math

BOX = (470, 520)
PROJECTION = {"lon_min": -11.0, "lon_max": 2.0, "lat_min": 49.8, "lat_max": 59.0}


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

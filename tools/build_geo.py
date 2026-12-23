"""Buduje data/geo/uk_ie.json z Natural Earth 1:10m. Uruchamiany ręcznie, nie przez aplikację.

    .venv\\Scripts\\python.exe tools\\build_geo.py [--source plik.geojson]

Bez `--source` pobiera dane z repozytorium Natural Earth. Tylko biblioteka standardowa.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from km.geo import BOX, PROJECTION, project  # noqa: E402

URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
    "master/geojson/ne_10m_admin_0_countries.geojson"
)
COUNTRIES = {"GBR", "IRL", "IMN"}
TOLERANCE_PX = 0.6
OUTPUT = ROOT / "data" / "geo" / "uk_ie.json"

Point = tuple[float, float]


def clip(ring: list[Point]) -> list[Point]:
    """Przycina pierścień (lon, lat) do prostokąta mapy (Sutherland-Hodgman)."""
    limits = [
        (0, PROJECTION["lon_min"], 1),
        (0, PROJECTION["lon_max"], -1),
        (1, PROJECTION["lat_min"], 1),
        (1, PROJECTION["lat_max"], -1),
    ]
    for axis, limit, sign in limits:
        result: list[Point] = []
        for i, current in enumerate(ring):
            previous = ring[i - 1]
            current_in = (current[axis] - limit) * sign >= 0
            previous_in = (previous[axis] - limit) * sign >= 0
            if current_in != previous_in:
                f = (limit - previous[axis]) / (current[axis] - previous[axis])
                result.append(tuple(p + f * (c - p) for p, c in zip(previous, current)))
            if current_in:
                result.append(current)
        ring = result
        if not ring:
            break
    return ring


def simplify(points: list[Point], tolerance: float) -> list[Point]:
    """Douglas-Peucker, wersja iteracyjna."""
    keep = {0, len(points) - 1}
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        (ax, ay), (bx, by) = points[first], points[last]
        dx, dy = bx - ax, by - ay
        length2 = dx * dx + dy * dy
        worst, index = 0.0, None
        for i in range(first + 1, last):
            px, py = points[i]
            f = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length2)) if length2 else 0.0
            distance = math.hypot(px - ax - f * dx, py - ay - f * dy)
            if distance > worst:
                worst, index = distance, i
        if index is not None and worst > tolerance:
            keep.add(index)
            stack += [(first, index), (index, last)]
    return [points[i] for i in sorted(keep)]


def simplify_ring(ring: list[Point]) -> list[Point]:
    """Upraszcza zamknięty pierścień, dzieląc go w punkcie najdalszym od początku."""
    far = max(range(len(ring)), key=lambda i: math.dist(ring[0], ring[i]))
    closed = [*ring, ring[0]]
    first = simplify(closed[: far + 1], TOLERANCE_PX)
    second = simplify(closed[far:], TOLERANCE_PX)
    return first[:-1] + second[:-1]


def to_path(ring: list[Point]) -> str:
    return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in ring) + " Z"


def build(geojson: dict) -> dict:
    paths: list[tuple[int, str]] = []
    found = set()
    for feature in geojson["features"]:
        code = feature["properties"].get("ADM0_A3")
        if code not in COUNTRIES:
            continue
        found.add(code)
        geometry = feature["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for polygon in polygons:
            # Tylko obrys zewnętrzny: w tej skali jeziora i dziury nie są widoczne.
            ring = clip([(p[0], p[1]) for p in polygon[0][:-1]])
            if len(ring) < 3:
                continue
            outline = simplify_ring([project(lat, lon) for lon, lat in ring])
            if len(outline) >= 3:
                paths.append((len(outline), to_path(outline)))
    if found != COUNTRIES:
        raise SystemExit(f"W danych brakuje krajów: {sorted(COUNTRIES - found)}")
    paths.sort(reverse=True)
    return {
        "source": "Natural Earth 1:10m Admin 0, domena publiczna",
        "box": list(BOX),
        "projection": PROJECTION,
        "paths": [path for _, path in paths],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="lokalny plik GeoJSON zamiast pobierania")
    args = parser.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=120) as response:
            raw = response.read()
    result = build(json.loads(raw))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{OUTPUT}: {len(result['paths'])} obrysów, {OUTPUT.stat().st_size} B")


if __name__ == "__main__":
    main()

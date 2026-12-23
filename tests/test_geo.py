"""Odwzorowanie mapy, odległości i upraszczanie obrysu."""

import json
from pathlib import Path

import pytest

from km.geo import BOX, haversine_km, project, route_km
from tools.build_geo import clip, simplify, simplify_ring

ROOT = Path(__file__).resolve().parents[1]
LONDON, ALNWICK, GLENFINNAN = (51.5320, -0.1240), (55.4156, -1.7060), (56.8762, -5.4316)

# Trasa domyślna ze spec/05-mapa-miejsc.md, niezależna od data/places.json.
DEFAULT_ROUTE = [
    LONDON, (51.7500, -1.2560), (51.4147, -2.1170), (51.8675, -2.2466), (54.0730, -2.1580),
    (54.4008, -0.7120), (54.7734, -1.5762), ALNWICK, GLENFINNAN,
]  # fmt: skip


def test_project_is_deterministic():
    assert project(*LONDON) == project(*LONDON)


def test_project_centres_the_rectangle_in_the_box():
    left, top = project(59.0, -11.0)
    right, bottom = project(49.8, 2.0)
    assert left == pytest.approx(BOX[0] - right)
    assert top == pytest.approx(BOX[1] - bottom)
    assert min(left, top) == pytest.approx(0)


def test_project_keeps_directions():
    assert project(*GLENFINNAN)[1] < project(*LONDON)[1]
    assert project(*GLENFINNAN)[0] < project(*ALNWICK)[0]


def test_every_place_fits_in_the_box():
    places = json.loads((ROOT / "data/places.json").read_text(encoding="utf-8"))["items"]
    points = [(place["lat"], place["lon"]) for place in places] + [*DEFAULT_ROUTE, (51.6600, -5.0600)]
    for lat, lon in points:
        x, y = project(lat, lon)
        assert 0 <= x <= BOX[0] and 0 <= y <= BOX[1], (lat, lon)


def test_haversine():
    assert haversine_km(LONDON, LONDON) == 0
    assert haversine_km(LONDON, ALNWICK) == pytest.approx(haversine_km(ALNWICK, LONDON))
    assert haversine_km((0, 0), (0, 180)) == pytest.approx(20015.1, abs=0.1)


def test_route_km_for_the_default_route():
    assert route_km(DEFAULT_ROUTE) == ([82, 70, 51, 245, 101, 69, 72, 282], 972)


def test_route_km_without_legs():
    assert route_km([]) == ([], 0)
    assert route_km([LONDON]) == ([], 0)


def test_clip_cuts_to_the_map_rectangle():
    ring = clip([(-20.0, 45.0), (10.0, 45.0), (10.0, 65.0), (-20.0, 65.0)])
    assert {(round(x, 6), round(y, 6)) for x, y in ring} == {(-11.0, 49.8), (2.0, 49.8), (2.0, 59.0), (-11.0, 59.0)}
    assert clip([(20.0, 50.0), (21.0, 50.0), (21.0, 51.0)]) == []


def test_simplify_respects_the_tolerance():
    assert simplify([(0, 0), (5, 0.5), (10, 0)], 0.6) == [(0, 0), (10, 0)]
    assert simplify([(0, 0), (5, 0.7), (10, 0)], 0.6) == [(0, 0), (5, 0.7), (10, 0)]
    square = [(0, 0), (5, 0), (10, 0), (10, 10), (0, 10)]
    assert simplify_ring(square) == [(0, 0), (10, 0), (10, 10), (0, 10)]


def test_outline_stays_in_the_box():
    paths = json.loads((ROOT / "data/geo/uk_ie.json").read_text(encoding="utf-8"))["paths"]
    assert paths
    for path in paths:
        numbers = [float(part) for part in path.split() if part not in ("M", "L", "Z")]
        assert all(0 <= x <= BOX[0] for x in numbers[::2])
        assert all(0 <= y <= BOX[1] for y in numbers[1::2])

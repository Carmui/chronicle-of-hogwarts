"""Tokeny motywów i kontrast (spec/zasady.md §4)."""

import re
from pathlib import Path

import pytest

from km.theme import COMMON, DEFAULT_HOUSE, HOUSES, contrast_ratio, icon_mask

ROOT = Path(__file__).resolve().parents[1]


def _pairs():
    yield "ink/bg", COMMON["ink"], COMMON["bg"]
    yield "ink/card", COMMON["ink"], COMMON["card"]
    yield "ink2/bg", COMMON["ink2"], COMMON["bg"]
    yield "ink2/card", COMMON["ink2"], COMMON["card"]
    yield "biały/neutral", COMMON["on_neutral"], COMMON["neutral"]
    for house in HOUSES.values():
        yield f"{house.key}: on_dark/d", COMMON["on_dark"], house.d
        yield f"{house.key}: on_dark/dd", COMMON["on_dark"], house.dd
        yield f"{house.key}: t/bg", house.t, COMMON["bg"]
        yield f"{house.key}: biały/t", "#FFFFFF", house.t
        yield f"{house.key}: on_c/c", house.on_c, house.c


@pytest.mark.parametrize(("name", "fg", "bg"), list(_pairs()))
def test_contrast_is_at_least_wcag_aa(name, fg, bg):
    assert contrast_ratio(fg, bg) >= 4.5, name


def test_contrast_ratio_reference_values():
    assert contrast_ratio("#000000", "#FFFFFF") == pytest.approx(21)
    assert contrast_ratio("#FFFFFF", "#000000") == pytest.approx(21)
    assert contrast_ratio("#777777", "#777777") == pytest.approx(1)
    assert contrast_ratio("#767676", "#FFFFFF") == pytest.approx(4.54, abs=0.01)


def test_houses_are_complete():
    assert list(HOUSES) == ["gryffindor", "slytherin", "ravenclaw", "hufflepuff"]
    assert DEFAULT_HOUSE in HOUSES
    for key, house in HOUSES.items():
        assert house.key == key
        for color in (house.d, house.dd, house.t, house.c, house.on_c):
            assert re.fullmatch(r"#[0-9A-F]{6}", color)


def test_icons_follow_the_shared_style():
    required = {
        "moon", "lion", "snake", "eagle", "badger", "search", "book", "door",
        "link", "close", "arrow-up", "arrow-down", "download",
    }  # fmt: skip
    icons = {path.stem: path.read_text(encoding="utf-8") for path in (ROOT / "static/icons").glob("*.svg")}
    assert required <= set(icons)
    assert {house.icon for house in HOUSES.values()} <= set(icons)
    for name, svg in icons.items():
        for attribute in ('viewBox="0 0 24 24"', 'stroke-width="1.8"', 'fill="none"', 'stroke="currentColor"'):
            assert attribute in svg, name


def test_icon_urls_are_local():
    assert "://" not in icon_mask("moon")


def test_internal_selectors_live_only_in_theme():
    for folder in ("km", "views"):
        for path in (ROOT / folder).rglob("*.py"):
            if path.name == "theme.py":
                continue
            source = path.read_text(encoding="utf-8")
            assert "data-testid" not in source, path
            assert "st-key-km_" not in source, path


def test_no_global_config_changes_or_old_components():
    for path in [ROOT / "app.py", *(ROOT / "km").rglob("*.py"), *(ROOT / "views").rglob("*.py")]:
        source = path.read_text(encoding="utf-8")
        assert "config.set_option" not in source, path
        assert "components.v1" not in source, path

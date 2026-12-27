"""Wczytywanie i walidacja danych (spec/dane.md).

Strony wołają `load_*()` bez argumentów. Każda funkcja zwraca `(items, meta)`.
Katalog danych wskazuje zmienna środowiskowa `KM_DATA_DIR`, domyślnie `data/`.
Walidatory to czyste funkcje: nie używają Streamlita ani dysku.
"""

from __future__ import annotations

import json
import math
import os
import re
from collections.abc import Callable, Collection, Mapping
from pathlib import Path
from typing import Any

import streamlit as st

from km.geo import BOX, PROJECTION
from km.theme import HOUSES

ROOT = Path(__file__).resolve().parents[1]

UNVERIFIED = "to be verified"
CATEGORIES = ("defensive", "offensive", "utility", "transfiguration", "unforgivable")
RELATION_TYPES = ("friend", "family", "family_conflict", "teacher", "conflict")
TRAITS = ("courage", "wisdom", "loyalty", "ambition")
BOTTLES = ("cone", "round", "square")
FILMS = ("1", "2", "3", "4", "5", "6", "7.1", "7.2")

_SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


class DataError(Exception):
    """Błąd danych z komunikatem gotowym do pokazania w interfejsie."""


# Sprawdzenia pól: funkcja zwraca opis błędu albo None.
Check = Callable[[Any], "str | None"]


def _text(max_length: int | None = None, pattern: str | None = None, hint: str = "") -> Check:
    def check(value: Any) -> str | None:
        if not isinstance(value, str) or not value.strip():
            return "must be a non-empty text"
        if max_length is not None and len(value) > max_length:
            return f"has {len(value)} characters, at most {max_length} allowed"
        if pattern is not None and not re.fullmatch(pattern, value):
            return f"has an invalid format ({hint}): {value!r}"
        return None

    return check


def _integer(low: int | None = None, high: int | None = None) -> Check:
    def check(value: Any) -> str | None:
        if not isinstance(value, int) or isinstance(value, bool):
            return "must be an integer"
        if (low is not None and value < low) or (high is not None and value > high):
            limits = f"{'' if low is None else low}–{'' if high is None else high}"
            return f"is out of range {limits}: {value}"
        return None

    return check


def _number(low: float, high: float) -> Check:
    def check(value: Any) -> str | None:
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            return "must be a number"
        return None if low <= value <= high else f"is out of range {low}–{high}: {value}"

    return check


def _one_of(allowed: Collection[str]) -> Check:
    def check(value: Any) -> str | None:
        if isinstance(value, str) and value in allowed:
            return None
        return f"has a value that is not allowed, {value!r}; allowed: {', '.join(allowed)}"

    return check


def _nullable(inner: Check) -> Check:
    return lambda value: None if value is None else inner(value)


def _list(item: Check, *, length: int | None = None, empty: bool = True, unique: bool = False,
          ascending: bool = False) -> Check:  # fmt: skip
    def check(value: Any) -> str | None:
        if not isinstance(value, list):
            return "must be a list"
        if not empty and not value:
            return "must not be empty"
        if length is not None and len(value) != length:
            return f"must have exactly {length} elements, has {len(value)}"
        for i, element in enumerate(value, start=1):
            if problem := item(element):
                return f"element {i} {problem}"
        if unique and len(set(value)) != len(value):
            return "contains duplicates"
        if ascending and value != sorted(value):
            return "must be in ascending order"
        return None

    return check


def _initials(value: Any) -> str | None:
    if isinstance(value, str) and 1 <= len(value) <= 3 and value.isalpha() and value.isupper():
        return None
    return "must have 1–3 capital letters"


_SLUG_CHECK = _text(pattern=_SLUG, hint="lowercase ASCII letters, digits and hyphens")
_VOLUME = _integer(1, 7)

_FIELDS: dict[str, dict[str, Check]] = {
    "volumes": {
        "id": _VOLUME,
        "title": _text(),
        "short_title": _text(),
        "chapters": _integer(1),
    },
    "houses": {"id": _one_of(HOUSES), "points": _integer(0)},
    "characters": {
        "id": _SLUG_CHECK,
        "name": _text(),
        "short_name": _text(),
        "initials": _initials,
        "house": _nullable(_one_of(HOUSES)),
        "affiliation": _nullable(_text()),
        "alias": _nullable(_text()),
        "born": _nullable(_text()),
        "died": _nullable(_text()),
        "ancestry": _nullable(_text()),
        "occupation": _nullable(_text()),
        "quidditch": _nullable(_text()),
        "groups": _nullable(_text()),
        "patronus": _nullable(_text()),
        "animagus": _nullable(_text()),
        "boggart": _nullable(_text()),
        "looks": _nullable(_text()),
        "wand": _nullable(_text()),
        "wand_core": _nullable(_text()),
        "volumes": _list(_VOLUME, empty=False, unique=True, ascending=True),
    },
    "relations": {
        # Zgodność z source_id i target_id sprawdza _rule_relations.
        "id": _text(pattern=rf"{_SLUG}--{_SLUG}", hint="<source_id>--<target_id>"),
        "source_id": _SLUG_CHECK,
        "target_id": _SLUG_CHECK,
        "type": _one_of(RELATION_TYPES),
        "strength": _integer(1, 3),
        "note": _text(),
    },
    "spells": {
        "id": _SLUG_CHECK,
        "name": _text(),
        "category": _one_of(CATEGORIES),
        "effect_short": _text(32),
        "description": _text(220),
        "wand_path": _text(),
        "uses_by_volume": _list(_integer(0), length=7),
        "cast_by": _list(_SLUG_CHECK, unique=True),
    },
    "potions": {
        "id": _SLUG_CHECK,
        "name": _text(),
        "effect": _text(),
        "appearance": _text(),
        "ingredients": _list(_text()),
        "volumes": _list(_VOLUME, unique=True, ascending=True),
        "bottle": _one_of(BOTTLES),
        "color": _text(pattern=r"#[0-9A-Fa-f]{6}", hint="#RRGGBB"),
    },
    "places": {
        "id": _SLUG_CHECK,
        "name": _text(),
        "lat": _number(-90, 90),
        "lon": _number(-180, 180),
        "role": _text(),
        "in_film": _text(220),
        "on_site": _text(240),
        "photo": _nullable(_text(pattern=rf"{_SLUG}\.jpg", hint="nazwa-pliku.jpg")),
        "photo_alt": _nullable(_text(120)),
        "photo_author": _nullable(_text()),
        "photo_license": _nullable(_text()),
        "photo_license_url": _nullable(_text(pattern=r"https://\S+", hint="https://…")),
        "photo_url": _nullable(_text(pattern=r"https://\S+", hint="https://…")),
        "films": _list(_one_of(FILMS), unique=True),
        "label_side": _one_of(("left", "right")),
        "label_dy": _integer(),
        "route_order": _nullable(_integer(1)),
    },
    "quiz": {"id": _SLUG_CHECK, "text": _text(), "answers": _list(lambda _: None, length=4)},
}

# Pola, które w rekordzie „do weryfikacji” mogą jeszcze nie mieć wartości, i zapis
# tego braku: `[]` w polu listowym, `None` w pozostałych. Rekord ze źródłem musi
# mieć je wypełnione. Wyjątek tymczasowy, znika w kroku 7 (spec/dane.md).
_DRAFT_FIELDS: dict[str, dict[str, list | None]] = {
    "characters": {"volumes": []},
    "relations": {"strength": None, "note": None},
    "spells": {"category": None, "description": None, "wand_path": None, "uses_by_volume": []},
    "potions": {"effect": None, "appearance": None, "color": None},
    "places": {"in_film": None, "on_site": None},
}

# Bez rekordu z tych zbiorów strona nie ma czego otworzyć.
_NEVER_EMPTY = ("places", "spells")

_META: dict[str, Check] = {
    "is_sample": lambda v: None if isinstance(v, bool) else "must be true or false",
    "updated": _text(pattern=r"\d{4}-\d{2}-\d{2}", hint="YYYY-MM-DD"),
}


def _fail(dataset: str, record: Any, problem: str) -> DataError:
    where = "" if record is None else f', record "{record}"'
    return DataError(f"data/{dataset}.json{where}: {problem}")


def _check_fields(record: dict, checks: dict[str, Check], drafts: Mapping[str, list | None] = {}) -> str | None:
    if missing := [name for name in checks if name not in record]:
        return f"missing field: {', '.join(missing)}"
    if unknown := sorted(set(record) - set(checks)):
        return f"unknown field: {', '.join(unknown)}"
    for name, check in checks.items():
        value = record[name]
        if name in drafts and value == drafts[name]:
            continue
        if problem := check(value):
            return f"field “{name}” {problem}"
    return None


def validate(dataset: str, raw: Any) -> tuple[list[dict], dict]:
    """Sprawdza jeden zbiór bez odwołań do innych zbiorów. Zwraca `(items, meta)`."""
    if not isinstance(raw, dict) or set(raw) != {"meta", "items"}:
        raise _fail(dataset, None, "the file must have exactly the keys “meta” and “items”")
    meta, items = raw["meta"], raw["items"]
    if not isinstance(meta, dict) or not isinstance(items, list):
        raise _fail(dataset, None, "“meta” must be an object and “items” a list")
    if problem := _check_fields(meta, {"dataset": _one_of((dataset,)), **_META}):
        raise _fail(dataset, None, f"meta: {problem}")

    checks = {**_FIELDS[dataset], "source": _text()}
    seen: set = set()
    for number, record in enumerate(items, start=1):
        if not isinstance(record, dict):
            raise _fail(dataset, f"no. {number}", "must be an object")
        record_id = record.get("id", f"no. {number}")
        drafts = _DRAFT_FIELDS.get(dataset, {}) if record.get("source") == UNVERIFIED else {}
        if problem := _check_fields(record, checks, drafts):
            raise _fail(dataset, record_id, problem)
        if record_id in seen:
            raise _fail(dataset, record_id, "duplicate id")
        seen.add(record_id)

    if dataset in _NEVER_EMPTY and not items:
        raise _fail(dataset, None, "must have at least one record")
    if rule := _RULES.get(dataset):
        rule(items)
    return items, meta


def _rule_houses(items: list[dict]) -> None:
    if missing := [key for key in HOUSES if key not in {item["id"] for item in items}]:
        raise _fail("houses", None, f"missing house: {', '.join(missing)}")


def _rule_relations(items: list[dict]) -> None:
    pairs: dict[frozenset, str] = {}
    for item in items:
        expected = f"{item['source_id']}--{item['target_id']}"
        if item["id"] != expected:
            raise _fail("relations", item["id"], f"id must equal “{expected}”")
        if item["source_id"] == item["target_id"]:
            raise _fail("relations", item["id"], "a character cannot be related to themselves")
        pair = frozenset((item["source_id"], item["target_id"]))
        if pair in pairs:
            raise _fail("relations", item["id"], f"this pair is already in record “{pairs[pair]}”")
        pairs[pair] = item["id"]


def _rule_places(items: list[dict]) -> None:
    orders: dict[int, str] = {}
    for item in items:
        # Zdjęcia bez autora i licencji nie wolno pokazać.
        if len({value is None for field, value in item.items() if field.startswith("photo")}) > 1:
            raise _fail("places", item["id"], "the photo* fields must be either all filled in or all empty")
        order = item["route_order"]
        if order is None:
            continue
        if order in orders:
            raise _fail("places", item["id"], f"route_order {order} is already used by “{orders[order]}”")
        orders[order] = item["id"]


def _rule_quiz(items: list[dict]) -> None:
    checks: dict[str, Check] = {
        "id": _SLUG_CHECK,
        "text": _text(60),
        "primary": _one_of(TRAITS),
        "secondary": _nullable(_one_of(TRAITS)),
    }
    for question in items:
        answers = question["answers"]
        for number, answer in enumerate(answers, start=1):
            problem = _check_fields(answer, checks) if isinstance(answer, dict) else "must be an object"
            if problem is None and answer["secondary"] == answer["primary"]:
                problem = "secondary is the same as primary"
            if problem:
                raise _fail("quiz", question["id"], f"answer {number}: {problem}")
        if len({answer["id"] for answer in answers}) != len(answers):
            raise _fail("quiz", question["id"], "duplicate answer id")
        if {answer["primary"] for answer in answers} != set(TRAITS):
            raise _fail("quiz", question["id"], "every trait must be primary exactly once")
    if len(items) != 7:
        raise _fail("quiz", None, f"there must be exactly 7 questions, found {len(items)}")


_RULES: dict[str, Callable[[list[dict]], None]] = {
    "houses": _rule_houses,
    "relations": _rule_relations,
    "places": _rule_places,
    "quiz": _rule_quiz,
}


def validate_references(dataset: str, items: list[dict], character_ids: Collection[str]) -> None:
    """Sprawdza, czy odwołania do postaci w `relations` i `spells` istnieją."""
    for item in items:
        used = [item["source_id"], item["target_id"]] if dataset == "relations" else item["cast_by"]
        if missing := [ref for ref in used if ref not in character_ids]:
            raise _fail(dataset, item["id"], f"no such character: {', '.join(missing)}")


def validate_geo(raw: Any) -> tuple[list[str], dict]:
    """Sprawdza obrys lądu. Zwraca `(paths, meta)`."""

    def fail(problem: str) -> DataError:
        return _fail("geo/uk_ie", None, problem)

    if not isinstance(raw, dict) or set(raw) != {"source", "box", "projection", "paths"}:
        raise fail("the file must have exactly the keys source, box, projection and paths")
    if raw["box"] != list(BOX) or raw["projection"] != PROJECTION:
        raise fail("box or projection does not match km/geo.py, run tools/build_geo.py")
    if problem := _text()(raw["source"]):
        raise fail(f"field “source” {problem}")
    if problem := _list(_text(pattern=r"M [\d.\- L]+ Z", hint="a path M … L … Z"), empty=False)(raw["paths"]):
        raise fail(f"field “paths” {problem}")
    return raw["paths"], {key: raw[key] for key in ("source", "box", "projection")}


def data_dir() -> Path:
    """Katalog danych: `KM_DATA_DIR` albo `data/` w katalogu projektu."""
    return Path(os.environ.get("KM_DATA_DIR") or ROOT / "data")


def _read(folder: str, dataset: str) -> Any:
    try:
        return json.loads((Path(folder) / f"{dataset}.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise _fail(dataset, None, "no such file") from None
    except json.JSONDecodeError as error:
        raise _fail(dataset, None, f"invalid JSON on line {error.lineno}: {error.msg}") from None
    except (OSError, UnicodeDecodeError) as error:
        raise _fail(dataset, None, f"the file cannot be read: {error}") from None


def _stamp(folder: Path, *datasets: str) -> tuple:
    """Czasy zmian plików. Są częścią klucza cache, więc edycja danych działa bez restartu."""
    result = []
    for dataset in datasets:
        path = folder / f"{dataset}.json"
        result.append(path.stat().st_mtime_ns if path.is_file() else None)
    return tuple(result)


@st.cache_data(show_spinner=False)
def _load(folder: str, dataset: str, stamp: tuple) -> tuple[list[dict], dict]:
    items, meta = validate(dataset, _read(folder, dataset))
    if dataset in ("relations", "spells"):
        characters, _ = validate("characters", _read(folder, "characters"))
        validate_references(dataset, items, {item["id"] for item in characters})
    return items, meta


@st.cache_data(show_spinner=False)
def _load_geo(folder: str, stamp: tuple) -> tuple[list[str], dict]:
    return validate_geo(_read(folder, "geo/uk_ie"))


def _load_current(dataset: str) -> tuple[list[dict], dict]:
    folder = data_dir()
    return _load(str(folder), dataset, _stamp(folder, dataset, "characters"))


def load_volumes() -> tuple[list[dict], dict]:
    """Tomy."""
    return _load_current("volumes")


def load_houses() -> tuple[list[dict], dict]:
    """Punkty domów (dane przykładowe). Nazwy i kolory domów są w `km.theme.HOUSES`."""
    return _load_current("houses")


def load_characters() -> tuple[list[dict], dict]:
    """Postacie."""
    return _load_current("characters")


def load_relations() -> tuple[list[dict], dict]:
    """Relacje między postaciami."""
    return _load_current("relations")


def load_spells() -> tuple[list[dict], dict]:
    """Zaklęcia."""
    return _load_current("spells")


def load_potions() -> tuple[list[dict], dict]:
    """Eliksiry."""
    return _load_current("potions")


def load_places() -> tuple[list[dict], dict]:
    """Miejsca na mapie."""
    return _load_current("places")


def load_quiz() -> tuple[list[dict], dict]:
    """Pytania quizu."""
    return _load_current("quiz")


def load_geo() -> tuple[list[str], dict]:
    """Obrys lądu: ścieżki SVG w polu 470×520 i opis odwzorowania."""
    folder = data_dir()
    return _load_geo(str(folder), _stamp(folder, "geo/uk_ie"))

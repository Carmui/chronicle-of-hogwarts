"""Walidacja i wczytywanie danych.

Reguły sprawdzamy na małych, poprawnych zbiorach z tego pliku, psutych po jednym
polu. Na prawdziwych danych sprawdzamy tylko, że się wczytują.
"""

import copy
import hashlib
import json
import re
from pathlib import Path

import pytest

from km import data
from km.data import DataError, validate, validate_geo, validate_references
from km.geo import BOX, PROJECTION

ROOT = Path(__file__).resolve().parents[1]
DATASETS = ("volumes", "houses", "characters", "relations", "spells", "potions", "places", "quiz")
SOURCE = "Przykładowe źródło"


def _character(id):
    return {
        "id": id, "name": "Jan Testowy", "short_name": "Jan", "initials": "JT", "house": None, "affiliation": None,
        "alias": None, "born": None, "died": None, "ancestry": None, "occupation": None, "quidditch": None, "groups": None,
        "patronus": None, "animagus": None, "boggart": None, "looks": None, "wand": None, "wand_core": None, "volumes": [1, 3],
    }  # fmt: skip


def _question(number):
    traits = ("courage", "wisdom", "loyalty", "ambition")
    return {
        "id": f"pytanie-{number}",
        "text": "Scena",
        "answers": [
            {"id": trait, "text": "Odpowiedź", "primary": trait, "secondary": None} for trait in traits
        ],
    }


PHOTO = {
    "photo": "london.jpg", "photo_alt": "Peron.", "photo_author": "Autor", "photo_license": "CC0 1.0",
    "photo_license_url": "https://a.pl/l", "photo_url": "https://a.pl/p",
}  # fmt: skip

ITEMS = {
    "volumes": [{"id": 1, "title": "Tytuł", "short_title": "Krótki", "chapters": 17}],
    "houses": [{"id": key, "points": 10} for key in ("gryffindor", "slytherin", "ravenclaw", "hufflepuff")],
    "characters": [_character("a"), _character("b")],
    "relations": [{"id": "a--b", "source_id": "a", "target_id": "b", "type": "friend", "strength": 2, "note": "Opis."}],
    "spells": [{
        "id": "accio", "name": "Accio", "category": "utility", "effect_short": "przywołuje", "description": "Opis.",
        "wand_path": "M 0 0 L 10 10", "uses_by_volume": [0, 1, 2, 3, 4, 5, 6], "cast_by": ["a"],
    }],
    "potions": [{
        "id": "eliksir", "name": "Eliksir", "effect": "Działa.", "appearance": "Zielony.", "ingredients": ["woda"],
        "volumes": [2], "bottle": "cone", "color": "#12ab9F",
    }],
    "places": [
        {"id": "london", "name": "London", "lat": 51.5, "lon": -0.1, "role": "dworzec", "in_film": "Scena.",
         "on_site": "Opis.", **PHOTO,
         "films": ["1", "7.2"], "label_side": "left", "label_dy": -4, "route_order": 1},
        {"id": "oxford", "name": "Oxford", "lat": 51.7, "lon": -1.2, "role": "schody", "in_film": "Scena.",
         "on_site": "Opis.", **dict.fromkeys(PHOTO),
         "films": [], "label_side": "right", "label_dy": 0, "route_order": None},
    ],
    "quiz": [_question(number) for number in range(1, 8)],
}  # fmt: skip


@pytest.fixture
def raw():
    """Poprawny zbiór do zepsucia w teście."""

    def build(dataset):
        return {
            "meta": {"dataset": dataset, "is_sample": False, "updated": "2026-12-23"},
            "items": [{**copy.deepcopy(item), "source": SOURCE} for item in ITEMS[dataset]],
        }

    return build


@pytest.mark.parametrize("dataset", DATASETS)
def test_valid_dataset_passes(raw, dataset):
    payload = raw(dataset)
    assert validate(dataset, payload) == (payload["items"], payload["meta"])


@pytest.mark.parametrize("dataset", DATASETS)
def test_every_field_is_required_and_unknown_fields_are_errors(raw, dataset):
    record_id = re.escape(str(raw(dataset)["items"][0]["id"]))
    for field in [*ITEMS[dataset][0], "source"]:
        payload = raw(dataset)
        del payload["items"][0][field]
        with pytest.raises(DataError, match=f"missing field: {field}"):
            validate(dataset, payload)
    payload = raw(dataset)
    payload["items"][0]["dodatkowe"] = 1
    with pytest.raises(DataError, match=rf'^data/{dataset}\.json, record "{record_id}": unknown field: dodatkowe$'):
        validate(dataset, payload)


@pytest.mark.parametrize(
    ("dataset", "field", "value"),
    [
        ("volumes", "id", 8),
        ("volumes", "id", "1"),
        ("volumes", "chapters", 0),
        ("volumes", "chapters", True),
        ("volumes", "title", " "),
        ("volumes", "source", ""),
        ("houses", "id", "durmstrang"),
        ("houses", "points", -1),
        ("characters", "id", "Zła Nazwa"),
        ("characters", "id", "a--b"),
        ("characters", "id", ["a"]),
        ("characters", "initials", "jt"),
        ("characters", "initials", "ABCD"),
        ("characters", "house", "durmstrang"),
        ("characters", "born", 1979),
        ("characters", "volumes", []),
        ("characters", "volumes", [2, 1]),
        ("characters", "volumes", [1, 1]),
        ("characters", "volumes", [0]),
        ("relations", "type", "enemy"),
        ("relations", "strength", 4),
        ("relations", "strength", None),
        ("relations", "target_id", "a"),
        ("spells", "category", "attack"),
        ("spells", "effect_short", "x" * 33),
        ("spells", "description", "x" * 221),
        ("spells", "uses_by_volume", [1] * 6),
        ("spells", "uses_by_volume", [1, 1, 1, 1, 1, 1, -1]),
        ("spells", "uses_by_volume", []),
        ("potions", "color", "#12345"),
        ("potions", "color", "red"),
        ("potions", "bottle", "jar"),
        ("potions", "ingredients", [""]),
        ("places", "lat", 91),
        ("places", "lat", float("nan")),
        ("places", "lon", "0"),
        ("places", "films", ["7"]),
        ("places", "label_side", "top"),
        ("places", "label_dy", 1.5),
        ("places", "in_film", None),
        ("places", "in_film", "x" * 221),
        ("places", "on_site", "x" * 241),
        ("places", "photo", "../london.jpg"),
        ("places", "photo_url", "javascript:alert(1)"),
        ("places", "photo_author", None),
        ("quiz", "answers", []),
        ("quiz", "answers", [1, 2, 3, 4]),
    ],
)
def test_bad_value_is_reported_with_file_and_record(raw, dataset, field, value):
    payload = raw(dataset)
    payload["items"][0][field] = value
    with pytest.raises(DataError) as error:
        validate(dataset, payload)
    record_id = payload["items"][0]["id"]
    assert str(error.value).startswith(f'data/{dataset}.json, record "{record_id}": ')


def test_unverified_record_may_have_unknown_values(raw):
    payload = raw("places")
    payload["items"][0].update(in_film=None, source="to be verified")
    validate("places", payload)
    payload["items"][0]["lat"] = None
    with pytest.raises(DataError, match="“lat” must be a number"):
        validate("places", payload)


LIST_FIELDS = {("characters", "volumes"), ("spells", "uses_by_volume")}
DRAFT_FIELDS = [
    ("characters", "volumes"),
    ("relations", "strength"),
    ("relations", "note"),
    ("spells", "category"),
    ("spells", "description"),
    ("spells", "wand_path"),
    ("spells", "uses_by_volume"),
    ("potions", "effect"),
    ("potions", "appearance"),
    ("potions", "color"),
    ("places", "in_film"),
    ("places", "on_site"),
]


@pytest.mark.parametrize(("dataset", "field"), DRAFT_FIELDS)
def test_missing_value_is_an_empty_list_only_in_list_fields(raw, dataset, field):
    missing, wrong = ([], None) if (dataset, field) in LIST_FIELDS else (None, [])
    payload = raw(dataset)
    payload["items"][0].update({field: missing, "source": "to be verified"})
    validate(dataset, payload)
    payload["items"][0][field] = wrong
    with pytest.raises(DataError, match=f"field “{field}”"):
        validate(dataset, payload)


@pytest.mark.parametrize("dataset", ("volumes", "characters", "spells"))
def test_duplicate_id(raw, dataset):
    payload = raw(dataset)
    payload["items"].append(copy.deepcopy(payload["items"][0]))
    with pytest.raises(DataError, match="duplicate id"):
        validate(dataset, payload)


@pytest.mark.parametrize("payload", [[], {}, {"items": []}, {"meta": {}, "items": {}}, {"meta": {}, "items": []}])
def test_bad_file_shape(payload):
    with pytest.raises(DataError, match=r"^data/volumes\.json: "):
        validate("volumes", payload)


def test_missing_house(raw):
    payload = raw("houses")
    payload["items"].pop()
    with pytest.raises(DataError, match="missing house: hufflepuff"):
        validate("houses", payload)


@pytest.mark.parametrize("record_id", ("a", "a-b", "b--a", "a--c", "a--b--c"))
def test_relation_id_is_built_from_both_characters(raw, record_id):
    payload = raw("relations")
    payload["items"][0]["id"] = record_id
    with pytest.raises(DataError, match=rf'^data/relations\.json, record "{record_id}": .*(“a--b”|<source_id>--<target_id>)'):
        validate("relations", payload)


def test_character_has_no_relation_with_itself(raw):
    payload = raw("relations")
    payload["items"][0].update(id="a--a", target_id="a")
    with pytest.raises(DataError, match='record "a--a": a character cannot be related to themselves'):
        validate("relations", payload)


def test_pair_of_characters_has_one_relation(raw):
    payload = raw("relations")
    reverse = {**payload["items"][0], "id": "b--a", "source_id": "b", "target_id": "a"}
    payload["items"].append(reverse)
    with pytest.raises(DataError, match='record "b--a": this pair is already in record “a--b”'):
        validate("relations", payload)


def test_route_order_is_unique(raw):
    payload = raw("places")
    payload["items"][1]["route_order"] = 1
    with pytest.raises(DataError, match='record "oxford": route_order 1'):
        validate("places", payload)


def test_quiz_rules(raw):
    def broken(change):
        payload = raw("quiz")
        change(payload["items"])
        with pytest.raises(DataError) as error:
            validate("quiz", payload)
        return str(error.value)

    assert "exactly 7 questions, found 6" in broken(lambda q: q.pop())
    assert "primary exactly once" in broken(lambda q: q[2]["answers"][0].update(primary="wisdom"))
    assert "secondary is the same" in broken(lambda q: q[0]["answers"][1].update(secondary="wisdom"))
    assert "duplicate answer id" in broken(lambda q: q[0]["answers"][1].update(id="courage"))
    assert "unknown field: icon" in broken(lambda q: q[0]["answers"][1].update(icon="smok"))
    assert "61 characters" in broken(lambda q: q[0]["answers"][1].update(text="x" * 61))


def test_references_must_exist(raw):
    relations, spells = raw("relations")["items"], raw("spells")["items"]
    validate_references("relations", relations, {"a", "b"})
    validate_references("spells", spells, {"a"})
    with pytest.raises(DataError, match='relations.json, record "a--b": no such character: b'):
        validate_references("relations", relations, {"a"})
    with pytest.raises(DataError, match='spells.json, record "accio": no such character: a'):
        validate_references("spells", spells, set())


def test_geo_validation():
    good = {"source": "x", "box": list(BOX), "projection": PROJECTION, "paths": ["M 1.0 2.0 L 3 4 L 5 6 Z"]}
    assert validate_geo(good)[0] == good["paths"]
    for change in ({"box": [1, 1]}, {"paths": []}, {"paths": ["<script>"]}, {"projection": {}}, {"source": ""}):
        with pytest.raises(DataError, match=r"^data/geo/uk_ie\.json: "):
            validate_geo({**good, **change})


def test_real_data_loads(data_dir):
    for dataset in (*DATASETS, "geo"):
        items, meta = getattr(data, f"load_{dataset}")()
        assert items, dataset
        assert meta, dataset


def test_loaders_read_from_km_data_dir_and_leave_data_untouched(data_dir):
    def fingerprint():
        files = sorted((ROOT / "data").rglob("*.json"))
        return {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in files}

    before = fingerprint()
    path = data_dir / "characters.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    template = payload["items"][0]
    payload["items"] += [{**template, "id": f"osoba-{number}"} for number in range(300)]
    path.write_text(json.dumps(payload), encoding="utf-8")

    items, _ = data.load_characters()
    assert len(items) == len(payload["items"])
    assert items[-1]["id"] == "osoba-299"
    assert fingerprint() == before


def test_edited_file_is_reloaded_without_clearing_the_cache(data_dir):
    path = data_dir / "houses.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    data.load_houses()
    payload["items"][0]["points"] = 7
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert data.load_houses()[0][0]["points"] == 7


@pytest.mark.parametrize("dataset", ("places", "spells"))
def test_dataset_a_page_opens_from_is_never_empty(raw, dataset):
    payload = raw(dataset)
    payload["items"] = []
    with pytest.raises(DataError, match=rf"^data/{dataset}\.json: must have at least one record"):
        validate(dataset, payload)


def test_broken_files_give_readable_errors(data_dir):
    path = data_dir / "characters.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["items"][0]["house"] = "durmstrang"
    path.write_text(json.dumps(payload), encoding="utf-8")
    record_id = payload["items"][0]["id"]
    with pytest.raises(DataError, match=rf'^data/characters\.json, record "{record_id}": field “house”'):
        data.load_characters()

    path.write_text('{"meta": {},\n "items": [}', encoding="utf-8")
    with pytest.raises(DataError, match=r"^data/characters\.json: invalid JSON on line 2"):
        data.load_characters()

    path.unlink()
    with pytest.raises(DataError, match=r"^data/characters\.json: no such file"):
        data.load_characters()

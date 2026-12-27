"""Characters: dane, rozkład sieci, stany strony i interakcje w przeglądarce."""

import json
import math
import random
import time
from html import escape
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from km.components.character_card import ROWS, card_html
from km.components.relation_graph import (
    BADGE_R,
    BADGES,
    CENTER_RING,
    CENTER_R,
    LABEL_H,
    MAX_NEIGHBOURS,
    NODE_R,
    SIZES,
    TYPES,
    circle_colors,
    drawing,
    hidden_text,
    layout,
    neighbours,
    ring_edges,
)
from km.data import RELATION_TYPES
from km.theme import COMMON, HOUSES, SEL_MENU, SEL_SCROLLER
from km.ui import normalize, sort_key_pl
from tools.screenshot import open_page, scroll_width, serve, wait_ready

ROOT = Path(__file__).resolve().parents[1]


def _items(name):
    return json.loads((ROOT / f"data/{name}.json").read_text(encoding="utf-8"))["items"]


PEOPLE = _items("characters")
RELATIONS = _items("relations")
BY_ID = {person["id"]: person for person in PEOPLE}


def _degree(person_id):
    return sum(person_id in (r["source_id"], r["target_id"]) for r in RELATIONS)


def _with_degree(condition):
    return next(person for person in PEOPLE if condition(_degree(person["id"])))


# --- Dane ---------------------------------------------------------------------


def test_minimum_of_records_and_everyone_has_a_relation():
    assert len(PEOPLE) >= 100
    assert [person["id"] for person in PEOPLE if not _degree(person["id"])] == []


def test_relations_point_to_people_and_pairs_are_unique():
    pairs = [frozenset((r["source_id"], r["target_id"])) for r in RELATIONS]
    assert all(len(pair) == 2 and pair <= set(BY_ID) for pair in pairs)
    assert len(set(pairs)) == len(pairs)


def test_key_fields_are_filled():
    assert all(person["volumes"] for person in PEOPLE)
    assert all(r["note"] and r["strength"] in (1, 2, 3) for r in RELATIONS)
    notes = [r["note"] for r in RELATIONS]
    assert len(set(notes)) == len(notes)
    assert all(person["house"] or person["affiliation"] for person in PEOPLE)


def test_everyone_has_details_and_a_source():
    fields = [field for field, _ in ROWS]
    assert [p["id"] for p in PEOPLE if not any(p[field] for field in fields)] == []
    assert all(p["source"].startswith("https://") for p in PEOPLE)
    houses = {p["id"]: p["house"] for p in PEOPLE}
    assert houses["xenophilius-lovegood"] == "ravenclaw" and houses["aberforth-dumbledore"] == "gryffindor"
    assert houses["alastor-moody"] is None  # źródło podaje, że jego dom jest nieznany


def test_hermione_record_and_relations():
    person = BY_ID["hermione-granger"]
    assert (person["house"], person["born"], person["patronus"]) == ("gryffindor", "19 September 1979", "otter")
    assert (person["wand"], person["wand_core"]) == ("vine, 10¾ inches", "dragon heartstring")
    assert person["ancestry"] == "Muggle-born" and person["volumes"] == [1, 2, 3, 4, 5, 6, 7]
    assert BY_ID["viktor-krum"]["house"] is None and BY_ID["viktor-krum"]["affiliation"] == "Durmstrang"
    pairs = [({r["source_id"], r["target_id"]}, r["type"]) for r in RELATIONS]
    found = {next(iter(p - {"hermione-granger"})): kind for p, kind in pairs if "hermione-granger" in p}
    friends = {
        "harry-potter", "ron-weasley", "ginny-weasley", "luna-lovegood",
        "neville-longbottom", "rubeus-hagrid", "viktor-krum",
    }  # fmt: skip
    required = {
        **dict.fromkeys(friends, "friend"),
        "draco-malfoy": "conflict",
        "severus-snape": "teacher",
        "minerva-mcgonagall": "teacher",
    }
    assert required.items() <= found.items()
    shown, _ = neighbours("hermione-granger", BY_ID, RELATIONS)
    assert set(required) <= {n.person["id"] for n in shown}  # wymagane osoby widać na okręgu


def test_family_and_family_in_conflict():
    kinds = {r["id"]: r["type"] for r in RELATIONS}
    assert kinds["molly-weasley--arthur-weasley"] == kinds["draco-malfoy--lucius-malfoy"] == "family"
    assert kinds["ron-weasley--percy-weasley"] == kinds["harry-potter--dudley-dursley"] == "family_conflict"
    assert kinds["lord-voldemort--bellatrix-lestrange"] == "teacher"
    assert set(kinds.values()) == set(BADGES) == set(RELATION_TYPES)


def test_data_covers_required_views():
    """Zrzuty wymagają osoby z małą siecią i z pełnym okręgiem. Układ dla 1 relacji sprawdza test `layout()`."""
    degrees = {_degree(person["id"]) for person in PEOPLE}
    assert min(degrees) <= 3 and max(degrees) > MAX_NEIGHBOURS


# --- Dobór osób ---------------------------------------------------------------


def _person(number, name=None):
    name = name or f"Osoba {number:02}"
    return {"id": f"p{number}", "name": name, "short_name": name, "initials": "O", "house": None, "affiliation": None}


def _relation(source, target, kind="friend", strength=1):
    return {"source_id": source, "target_id": target, "type": kind, "strength": strength, "note": "n"}


def test_strongest_relations_stay_then_alphabetical():
    people = {p["id"]: p for p in (_person(i) for i in range(16))}
    relations = [_relation("p0", f"p{i}", strength=3 if i == 15 else 1) for i in range(1, 16)]
    shown, hidden = neighbours("p0", people, relations)
    assert hidden == 3
    assert [n.person["id"] for n in shown] == [*(f"p{i}" for i in range(1, 12)), "p15"]


def test_groups_and_polish_order_on_the_ring():
    names = ["Środek", "Łucja", "Zoe", "Lena", "Adam", "Ewa", "Bea", "Iga"]
    people = {p["id"]: p for p in (_person(i, name) for i, name in enumerate(names))}
    kinds = {"p1": "friend", "p2": "friend", "p3": "friend", "p4": "conflict", "p5": "teacher", "p6": "family", "p7": "family_conflict"}
    relations = [_relation(key, "p0", kind) for key, kind in kinds.items()]
    shown, _ = neighbours("p0", people, relations)
    assert [n.person["name"] for n in shown] == ["Lena", "Łucja", "Zoe", "Bea", "Iga", "Ewa", "Adam"]
    assert neighbours("p0", people, relations[::-1])[0] == shown  # kolejność w pliku nie ma znaczenia


def test_teacher_label_depends_on_direction():
    people = {p["id"]: p for p in (_person(0), _person(1))}
    relations = [_relation("p0", "p1", "teacher")]
    assert neighbours("p1", people, relations)[0][0].type_label == "teacher"
    assert neighbours("p0", people, relations)[0][0].type_label == "student"


@pytest.mark.parametrize(
    ("count", "text"),
    [(0, ""), (1, "1 weaker relationship hidden"), (3, "3 weaker relationships hidden"), (16, "16 weaker relationships hidden")],
)
def test_hidden_text(count, text):
    assert hidden_text(count) == text


def test_circle_colors():
    assert circle_colors({"house": "hufflepuff"}) == (HOUSES["hufflepuff"].c, COMMON["ink"])
    assert circle_colors({"house": None}) == (COMMON["neutral"], "#FFFFFF")


# --- Rozkład ------------------------------------------------------------------


def _label_box(node):
    return node["label_x"], node["label_y"], node["label_x"] + node["label_w"], node["label_y"] + LABEL_H


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _crosses(line, box):
    """Czy odcinek wchodzi do prostokąta (obcinanie Lianga-Barsky'ego)."""
    x1, y1, x2, y2 = line
    low, high = 0.0, 1.0
    for delta, start, minimum, maximum in ((x2 - x1, x1, box[0], box[2]), (y2 - y1, y1, box[1], box[3])):
        if delta == 0:
            if not minimum <= start <= maximum:
                return False
            continue
        a, b = sorted(((minimum - start) / delta, (maximum - start) / delta))
        low, high = max(low, a), min(high, b)
    return low <= high


def _distance_to_box(x, y, box):
    return math.hypot(max(box[0] - x, 0, x - box[2]), max(box[1] - y, 0, y - box[3]))


def _check_geometry(labels, edges, size):
    result = drawing(labels, edges, [1] * len(labels), *size)
    nodes, (width, height) = result["nodes"], size
    boxes = [_label_box(node) for node in nodes]
    center = (width / 2, height / 2)
    for i, (node, box) in enumerate(zip(nodes, boxes, strict=True)):
        assert box[0] >= 0 and box[1] >= 0 and box[2] <= width and box[3] <= height, "etykieta poza polem"
        assert math.dist((node["x"], node["y"]), center) == pytest.approx(result["radius"], abs=0.2)
        assert math.dist((node["x"], node["y"]), center) > CENTER_R + NODE_R + 10
        assert _distance_to_box(*center, box) > result["radius"] + NODE_R, "etykieta nie leży na zewnątrz okręgu"
        assert not any(_overlap(box, other) for other in boxes[i + 1 :]), "etykiety na sobie"
        assert not any(_crosses(line, box) for line in (*result["spokes"], *result["edges"])), "linia przez etykietę"
        assert all(_distance_to_box(n["x"], n["y"], box) > NODE_R for n in nodes), "etykieta na kole"
        assert all(math.dist((node["x"], node["y"]), (n["x"], n["y"])) > 2 * NODE_R for n in nodes[i + 1 :])


@pytest.mark.parametrize("size", SIZES)
def test_real_people_have_clean_geometry(size):
    for person in PEOPLE:
        shown, _ = neighbours(person["id"], BY_ID, RELATIONS)
        edges = ring_edges([n.person["id"] for n in shown], RELATIONS)
        labels = [n.person["short_name"] for n in shown]
        _check_geometry(labels, edges, size)
        result = drawing(labels, edges, [len(BADGES[n.relation["type"]]) for n in shown], *size)
        badges = [point for points in result["badges"] for point in points]
        for i, (x, y) in enumerate(badges):
            assert math.dist((x, y), (size[0] / 2, size[1] / 2)) > CENTER_R + CENTER_RING + BADGE_R, "znaczek na środku"
            assert all(math.dist((x, y), (n["x"], n["y"])) > NODE_R + BADGE_R for n in result["nodes"]), "znaczek na kole"
            assert all(math.dist((x, y), other) > 2 * BADGE_R for other in badges[i + 1 :]), "znaczki na sobie"


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("count", range(1, MAX_NEIGHBOURS + 1))
def test_any_number_and_length_of_labels(size, count):
    """Wszystkie możliwe linie na obwodzie i etykiety od krótkich po bardzo długie."""
    edges = [(a, b) for a in range(count) for b in range(a)]
    generator = random.Random(count)
    for lengths in ([1] * count, [40] * count, [generator.randint(1, 20) for _ in range(count)]):
        _check_geometry(["M" * length for length in lengths], edges, size)


def test_layout_is_deterministic_and_starts_at_the_top():
    labels = ["Harry", "Ron", "McGonagall", "Draco"]
    first = layout(labels, 720, 560)
    assert first == layout(labels, 720, 560)
    assert first.nodes[0].x == 360 and first.nodes[0].y < 280
    assert first.nodes[1].x > 360  # dalej zgodnie z ruchem wskazówek zegara
    assert layout([], 720, 560).nodes == []


# --- Karta --------------------------------------------------------------------


def test_card_links_to_the_source_of_the_person():
    for person in PEOPLE:
        assert f'href="{escape(person["source"])}"' in card_html(person), person["id"]
    assert "ch-source" not in card_html({**person, "source": "to be verified"})
    both = card_html({**person, "source": f"https://example.org/ ; {person['source']}"})
    assert f'href="{escape(person["source"])}"' in both and "example.org" not in both


def test_short_names_are_unique():
    names = [person["short_name"] for person in PEOPLE]
    assert sorted(names) == sorted(set(names))


def test_card_skips_empty_rows_and_escapes_text():
    person = {**BY_ID["hermione-granger"], "name": "<b>X</b>", "patronus": None, "volumes": [2]}
    html = card_html(person)
    assert "<b>" not in html and "Patronus" not in html and "Born" in html
    assert 'aria-label="Book 2: appears"' in html and 'aria-label="Book 1: does not appear"' in html
    empty = dict.fromkeys((*(field for field, _ in ROWS), "house", "affiliation"))
    html = card_html({**person, **empty})
    assert "<dl>" not in html and "<p>" not in html and "None" not in html
    assert "<p>Durmstrang</p>" in card_html(BY_ID["viktor-krum"])


# --- AppTest ------------------------------------------------------------------


@pytest.fixture
def characters_app():
    """Strona Postacie z podanym stanem wspólnym."""

    def start(**state):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        for key, value in state.items():
            at.session_state[key] = value
        at.switch_page("views/characters.py").run()
        assert not at.exception and not at.error
        return at

    return start


def _component(at, name):
    found = [c.proto for c in at.get("bidi_component") if c.proto.component_name == name]
    return json.loads(found[0].json) if found else None


def _list(at):
    data = _component(at, "km_pick_list")
    return [row["id"] for row in data["rows"]] if data else []


def _html(at):
    return "\n".join(element.proto.body for element in at.html)


def _shown_person(at):
    """Osoba w środku sieci; sprawdza też kartę."""
    center = _component(at, "km_relation_graph")["center"]
    assert f'<h2>{center["name"]}</h2>' in _html(at)
    return center["id"]


def test_default_view(characters_app):
    at = characters_app()
    assert _shown_person(at) == "harry-potter"
    assert _component(at, "km_pick_list")["selected"] == "harry-potter"
    names = [BY_ID[person_id]["name"] for person_id in _list(at)]
    assert len(names) == len(PEOPLE) and names == sorted(names, key=sort_key_pl)
    assert "ch_close_volume" not in {button.key for button in at.button}


def test_house_filter(characters_app):
    at = characters_app()
    at.button(key="km_pill_ch_house_hufflepuff_dot_hufflepuff").click().run()
    assert at.session_state["character_house_filter"] == "hufflepuff"
    assert set(_list(at)) == {p["id"] for p in PEOPLE if p["house"] == "hufflepuff"}
    assert _shown_person(at) == "harry-potter"  # wypadła z listy, ale zostaje
    at.button(key="km_pill_ch_house_all").click().run()
    assert len(_list(at)) == len(PEOPLE)


def test_search_ignores_case_and_polish_letters(characters_app):
    at = characters_app()
    at.text_input(key="ch_search").input("  LÚNA ").run()
    assert "luna-lovegood" in _list(at)
    assert set(_list(at)) == {p["id"] for p in PEOPLE if "Luna" in p["name"]}
    at.text_input(key="ch_search").input("weasley").run()
    assert set(_list(at)) == {p["id"] for p in PEOPLE if "Weasley" in p["name"]}


def test_volume_filter_and_its_badge(characters_app):
    at = characters_app(volume=1)
    assert set(_list(at)) == {p["id"] for p in PEOPLE if 1 in p["volumes"]}
    assert "luna-lovegood" not in _list(at)
    title = next(v["short_title"] for v in _items("volumes") if v["id"] == 1)
    assert "Characters from the chosen book" in _html(at)
    assert at.button(key="ch_close_volume").label == f"Close {title}"
    at.button(key="ch_close_volume").click().run()
    assert at.session_state["volume"] is None and len(_list(at)) == len(PEOPLE)


def test_empty_list_and_clearing_all_filters(characters_app):
    at = characters_app(volume=1, character_house_filter="hufflepuff")
    at.text_input(key="ch_search").input("harry").run()
    assert _component(at, "km_pick_list") is None
    assert "No one matches the filters" in _html(at)
    assert _shown_person(at) == "harry-potter"
    assert at.button(key="km_reset_ch_none").label == "Clear filters"
    at.button(key="km_reset_ch_none").click().run()
    assert not at.exception
    assert at.session_state["volume"] is None and at.session_state["character_house_filter"] is None
    assert at.text_input(key="ch_search").value == ""
    assert len(_list(at)) == len(PEOPLE)


def test_returning_from_another_page_keeps_person_and_filter(characters_app):
    at = characters_app(character_id="draco-malfoy", character_house_filter="slytherin")
    at.switch_page("views/map.py").run()
    at.switch_page("views/characters.py").run()
    assert _shown_person(at) == "draco-malfoy"
    assert set(_list(at)) == {p["id"] for p in PEOPLE if p["house"] == "slytherin"}


@pytest.mark.parametrize("person", PEOPLE, ids=lambda person: person["id"])
def test_every_person_opens(characters_app, person):
    at = characters_app(character_id=person["id"])
    assert _shown_person(at) == person["id"]
    data = _component(at, "km_relation_graph")
    assert len(data["nodes"]) == min(_degree(person["id"]), MAX_NEIGHBOURS)
    assert data["hidden"] == hidden_text(max(_degree(person["id"]) - MAX_NEIGHBOURS, 0))


def _write(path, dataset, items):
    raw = {"meta": {"dataset": dataset, "is_sample": True, "updated": "2026-12-24"}, "items": items}
    path.write_text(json.dumps(raw), encoding="utf-8")


def _generate(data_dir, people, relations):
    """Zapisuje w kopii danych wygenerowane postacie i relacje. Id Harry'ego zostaje, bo od niego zaczyna strona."""
    generator = random.Random(3)
    houses = [*HOUSES, None]
    base = {**BY_ID["harry-potter"], "source": "own work"}
    items = [base] + [
        {**base, "id": f"osoba-{i}", "name": f"Osoba {i}", "short_name": f"Osoba {i}", "initials": "O",
         "house": houses[i % 5], "affiliation": None}
        for i in range(1, people)
    ]  # fmt: skip
    ids = [item["id"] for item in items]
    pairs = {(ids[0], other) for other in ids[1:21]}
    while len(pairs) < relations:
        a, b = sorted(generator.sample(range(people), 2))
        pairs.add((ids[a], ids[b]))
    _write(data_dir / "characters.json", "characters", items)
    _write(
        data_dir / "relations.json",
        "relations",
        [
            {"id": f"{a}--{b}", "source_id": a, "target_id": b, "type": ("friend", "conflict", "teacher")[i % 3],
             "strength": i % 3 + 1, "note": "Zdanie testowe.", "source": "own work"}
            for i, (a, b) in enumerate(sorted(pairs))
        ],
    )  # fmt: skip
    spells = json.loads((data_dir / "spells.json").read_text(encoding="utf-8"))
    for spell in spells["items"]:
        spell["cast_by"] = []
    (data_dir / "spells.json").write_text(json.dumps(spells), encoding="utf-8")


def _widget_count(at):
    return len(at.get("bidi_component")) + len(at.button) + len(at.text_input)


def test_300_people_render_fast_with_constant_widgets(characters_app, data_dir):
    before = _widget_count(characters_app())
    _generate(data_dir, 300, 600)
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    at.switch_page("views/characters.py")
    start = time.perf_counter()
    at.run()
    elapsed = time.perf_counter() - start
    assert not at.exception and not at.error
    assert len(_list(at)) == 300
    assert len(_component(at, "km_relation_graph")["nodes"]) == MAX_NEIGHBOURS
    assert _widget_count(at) == before
    assert elapsed < 3


# --- Przeglądarka -------------------------------------------------------------


@pytest.fixture
def open_characters(browser, app_url):
    """Otwiera Postacie w osobnej sesji. Błędy konsoli przerywają test na końcu."""
    contexts, messages = [], []

    def opener(house="gryffindor", width=1600, url=app_url, **options):
        context = browser.new_context(viewport={"width": width, "height": 1000}, **options)
        contexts.append(context)
        page = context.new_page()
        # Mały skrypt testowy nie ma obok siebie katalogu `static/`, więc nie wczyta fontów.
        ignored = ("/_stcore/",) if url == app_url else ("/_stcore/", "/app/static/")
        page.on("console", lambda m: messages.append(m.text)
                if m.type in ("error", "warning") and not any(i in m.location["url"] for i in ignored) else None)  # fmt: skip
        page.on("pageerror", lambda error: messages.append(str(error)))
        if url == app_url:
            open_page(page, url, "characters", house)
        else:
            page.goto(url)
        page.locator(".st-key-ch_graph .center").wait_for()
        wait_ready(page)
        return page

    yield opener
    for context in contexts:
        context.close()
    assert messages == []


def _node(page, person_id):
    return page.locator(f'.st-key-ch_graph .node[data-id="{person_id}"] button')


def _row(page, person_id):
    return page.locator(f'.st-key-ch_list button[data-id="{person_id}"]')


def _wait_person(page, person_id):
    """Sieć, karta i lista pokazują tę samą osobę."""
    name = BY_ID[person_id]["name"]
    page.locator(f'.st-key-ch_graph .center[aria-label="{name}"]').wait_for()
    page.locator(".st-key-ch_card h2").get_by_text(name, exact=True).wait_for()
    page.locator(f'.st-key-ch_list button[data-id="{person_id}"][aria-current="true"]').wait_for()
    wait_ready(page)


FOCUSED = """() => { let e = document.activeElement;
  while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement; return e?.ariaLabel ?? e?.textContent; }"""


def test_walk_through_the_network(open_characters):
    page = open_characters()
    for person_id in ("hermione-granger", "draco-malfoy"):
        _node(page, person_id).click()
        _wait_person(page, person_id)
    row = _row(page, "draco-malfoy").bounding_box()
    box = page.locator(".st-key-ch_list .list").bounding_box()
    assert box["y"] <= row["y"] and row["y"] + row["height"] <= box["y"] + box["height"]


def test_walk_with_keyboard_only(open_characters):
    page = open_characters()
    shown, _ = neighbours("harry-potter", BY_ID, RELATIONS)
    _row(page, "harry-potter").focus()
    for neighbour in shown:  # Tab idzie w kolejności rozkładu
        page.keyboard.press("Tab")
        assert page.evaluate(FOCUSED) == f"{neighbour.person['name']}, {neighbour.type_label}"
        page.locator(".st-key-ch_graph .note span").get_by_text(neighbour.relation["note"], exact=True).wait_for()
    outline = _node(page, shown[-1].person["id"]).evaluate(
        "e => [getComputedStyle(e).outlineWidth, getComputedStyle(e).outlineOffset, getComputedStyle(e).outlineColor]"
    )
    assert outline == ["2px", "2px", "rgb(163, 38, 42)"]
    page.keyboard.press("Enter")
    _wait_person(page, shown[-1].person["id"])
    # Fokus przechodzi na środek, więc Tab prowadzi do pierwszej nowej osoby.
    assert page.evaluate(FOCUSED) == shown[-1].person["name"]
    page.keyboard.press("Tab")
    first = neighbours(shown[-1].person["id"], BY_ID, RELATIONS)[0][0]
    assert page.evaluate(FOCUSED) == f"{first.person['name']}, {first.type_label}"
    page.keyboard.press("Space")
    _wait_person(page, first.person["id"])


def test_hover_dims_the_rest_and_shows_the_note(open_characters):
    page = open_characters()
    note = page.locator(".st-key-ch_graph .note")
    idle = hidden_text(max(_degree("harry-potter") - MAX_NEIGHBOURS, 0))
    assert note.inner_text().strip() == idle
    _node(page, "draco-malfoy").hover()
    text = next(r["note"] for r in RELATIONS if r["id"] == "harry-potter--draco-malfoy")
    note.get_by_text(text, exact=True).wait_for()
    assert note.locator("strong").inner_text() == "Draco Malfoy · Slytherin · conflict"
    assert not note.locator(".hidden-count").is_visible()  # ustępuje opisowi
    page.wait_for_timeout(250)
    opacity = "all => [...new Set(all.map((e) => getComputedStyle(e).opacity))]"
    graph = page.locator(".st-key-ch_graph .stage")
    assert graph.locator(".node:not(.on), line:not(.on)").evaluate_all(opacity) == ["0.25"]
    assert graph.locator(".node.on, line.on").evaluate_all(opacity) == ["1"]
    assert graph.locator(".node.on, line.on").count() == 2
    page.mouse.move(5, 500)
    page.wait_for_timeout(250)
    assert graph.locator(".node, line").evaluate_all(opacity) == ["1"]
    assert note.inner_text().strip() == idle


def test_list_and_search(open_characters):
    page = open_characters("slytherin")
    _row(page, "luna-lovegood").click()
    _wait_person(page, "luna-lovegood")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    names = sorted((p["name"] for p in PEOPLE), key=sort_key_pl)
    following = names[names.index("Luna Lovegood") + 1]
    _wait_person(page, next(p["id"] for p in PEOPLE if p["name"] == following))
    search = page.get_by_role("textbox", name="Search characters")
    search.press_sequentially("dobb")  # lista zawęża się w trakcie pisania
    matching = [p["id"] for p in sorted(PEOPLE, key=lambda p: sort_key_pl(p["name"])) if "dobb" in normalize(p["name"])]
    page.locator(".st-key-ch_list button").nth(len(matching)).wait_for(state="detached")
    rows = page.locator(".st-key-ch_list button").evaluate_all("all => all.map((e) => e.dataset.id)")
    assert rows == matching and "dobby" in rows
    search.press_sequentially("xx")
    page.get_by_text("No one matches the filters").wait_for()
    page.get_by_role("button", name="Clear filters").click()
    page.locator(".st-key-ch_list button").nth(len(PEOPLE) - 1).wait_for()
    assert search.input_value() == ""


def test_filter_and_person_survive_other_page(open_characters):
    page = open_characters("hufflepuff")
    _row(page, "luna-lovegood").click()
    _wait_person(page, "luna-lovegood")
    page.get_by_role("button", name="Ravenclaw", exact=True).click()
    page.locator('.st-key-ch_list button[data-id="harry-potter"]').wait_for(state="detached")
    page.locator(SEL_MENU).get_by_role("link", name="Map of Places").click()
    page.wait_for_url("**/map*")
    wait_ready(page)  # nagłówek przerysowuje się po zmianie adresu
    page.locator(SEL_MENU).get_by_role("link", name="Characters").click()
    page.wait_for_url("**/characters?house=hufflepuff")
    _wait_person(page, "luna-lovegood")
    expected = sum(p["house"] == "ravenclaw" for p in PEOPLE)
    assert page.locator(".st-key-ch_list button").count() == expected


def test_labels_fit_and_relation_styles_differ(open_characters):
    page = open_characters()
    clipped = "all => all.filter((e) => e.scrollWidth > e.clientWidth).map((e) => e.textContent)"
    fewest = min(PEOPLE, key=lambda person: _degree(person["id"]))["id"]
    for person_id in ("harry-potter", _with_degree(lambda n: n > MAX_NEIGHBOURS)["id"], fewest):
        # Wybór z listy działa też, gdy osoby nie widać w bieżącej sieci.
        _row(page, person_id).click()
        _wait_person(page, person_id)
        assert page.locator(".st-key-ch_graph .label").evaluate_all(clipped) == []
        hidden = page.locator(".st-key-ch_graph .hidden-count")
        assert hidden.inner_text() == hidden_text(max(_degree(person_id) - MAX_NEIGHBOURS, 0))
    legend = page.locator(".st-key-ch_graph .legend")
    masks = "all => all.map((e) => getComputedStyle(e.firstElementChild).maskImage)"
    assert len(set(legend.locator(".badge").evaluate_all(masks))) == len(TYPES)
    assert legend.inner_text().split() == ["friend", "or", "ally", "family", "teacher", "conflict"]
    assert len(set(legend.locator("> span").evaluate_all("all => all.map((e) => e.offsetTop)"))) == 1  # jeden wiersz


def test_source_link_focus_is_visible_on_the_dark_card(open_characters):
    page = open_characters()
    link = page.locator(".ch-source a")
    link.focus()
    page.keyboard.press("Shift")  # fokus z klawiatury, więc obrys jest widoczny
    style = "e => [getComputedStyle(e).outlineStyle, getComputedStyle(e).outlineWidth, getComputedStyle(e).outlineColor]"
    assert link.evaluate(style) == ["solid", "2px", "rgb(246, 239, 221)"]  # `on_dark`


def test_badge_shows_the_relation_type_and_is_clickable(open_characters):
    page = open_characters()
    _row(page, "ron-weasley").click()
    _wait_person(page, "ron-weasley")
    shown, _ = neighbours("ron-weasley", BY_ID, RELATIONS)
    badges = page.locator(".st-key-ch_graph .stage .badge")
    assert badges.evaluate_all("all => all.map((e) => e.dataset.type)") == [
        badge for n in shown for badge in BADGES[n.relation["type"]]
    ]
    page.locator('.st-key-ch_graph .node[data-id="molly-weasley"] .badge').click()
    _wait_person(page, "molly-weasley")


@pytest.mark.parametrize("width", (700, 900, 1100, 1280, 1440, 1600))
def test_columns_follow_the_window(open_characters, width):
    page = open_characters(width=width)
    assert scroll_width(page) <= width
    side, graph, card = (page.locator(f".st-key-ch_{n}").bounding_box() for n in ("side", "graph", "card"))
    stage = page.locator(".st-key-ch_graph .stage").bounding_box()
    assert stage["x"] >= graph["x"] and stage["x"] + stage["width"] <= graph["x"] + graph["width"] + 0.5
    if width < 900:
        assert graph["y"] > side["y"] + side["height"] and card["y"] > graph["y"] + graph["height"]
        return
    narrow = width < 1000 or 1280 <= width < 1440
    assert side["width"] == (252 if narrow else 292) and graph["x"] > side["x"] + side["width"]
    if width >= 1280:
        assert card["width"] == (372 if width >= 1440 else 356) and card["x"] > graph["x"] + graph["width"]
        bottom = page.locator(".st-key-ch_list .list").bounding_box()
        assert bottom["y"] + bottom["height"] == pytest.approx(976, abs=2)
    else:
        assert card["x"] == graph["x"] and card["y"] >= graph["y"] + graph["height"]


@pytest.mark.parametrize("size", ((1280, 880), (1440, 880), (1920, 911), (1920, 945)))
def test_page_fits_without_vertical_scrolling(open_characters, size):
    page = open_characters(width=size[0])
    page.set_viewport_size({"width": size[0], "height": size[1]})
    fits = "s => { const e = document.querySelector(s); return e.scrollHeight <= e.clientHeight; }"
    page.wait_for_function(fits, arg=SEL_SCROLLER, timeout=5000)
    # Harry ma ukryte relacje i jedną z najdłuższych kart. Opis relacji też nie może wydłużyć strony.
    _wait_person(page, "harry-potter")
    assert page.locator(".st-key-ch_graph .hidden-count").inner_text().endswith("relationships hidden")
    page.wait_for_function(fits, arg=SEL_SCROLLER, timeout=5000)
    for node in page.locator(".st-key-ch_graph .node button").all():
        node.hover()
        assert page.evaluate(fits, SEL_SCROLLER)
    # Każda inna karta wstawiona w to samo miejsce kończy się nad dolnym marginesem.
    bottoms = page.locator(".st-key-ch_card .ch-card").evaluate(
        """(card, all) => { const host = card.parentElement; return all.map((html) => {
             host.querySelector('.ch-card').outerHTML = html;
             const last = host.querySelector('.ch-card').lastElementChild; // kwadraty tomów
             return last.getBoundingClientRect().bottom + 26; }); }""",
        [card_html(person) for person in PEOPLE],
    )
    assert max(bottoms) <= size[1] - 24
    # Karta sięga od tytułu sieci do dołu listy, a jej treść nie wychodzi poza ramkę.
    card, title, people = (page.locator(s).bounding_box() for s in (".ch-card", ".st-key-ch_network h2", ".st-key-ch_list .list"))
    assert card["y"] == pytest.approx(title["y"], abs=2)
    assert card["y"] + card["height"] == pytest.approx(people["y"] + people["height"], abs=2)


STANDALONE = """
import runpy
import streamlit as st
from km.theme import inject_css

st.set_page_config(layout="wide")
defaults = {{"house": "gryffindor", "volume": 3, "character_id": "hermione-granger", "character_house_filter": None}}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)
inject_css()
with st.container(key="km_page"):
    runpy.run_path({view!r})
"""


@pytest.mark.parametrize("width", (1280, 1600))
def test_volume_badge_in_browser(open_characters, tmp_path, width):
    """Filtr tomu ustawia strona Home, więc tu stronę uruchamia mały skrypt z gotowym stanem."""
    script = tmp_path / "app.py"
    script.write_text(STANDALONE.format(view=str(ROOT / "views/characters.py")), encoding="utf-8")
    with serve(script) as url:
        page = open_characters(url=url, width=width)
        badge = page.locator(".st-key-ch_volume")
        assert badge.locator(".book").inner_text().split() == ["Book", "3", "Prisoner", "of", "Azkaban"]
        sizes = badge.locator(".page span").evaluate_all("all => all.map((e) => parseFloat(getComputedStyle(e).fontSize))")
        assert min(sizes) >= 12.5
        filters = page.locator(".st-key-ch_filters").bounding_box()
        assert badge.bounding_box()["x"] + badge.bounding_box()["width"] + 9 <= filters["x"]  # krzyżyk wystaje o 9 px
        top = page.locator(".st-key-ch_side").bounding_box()["y"]
        assert badge.bounding_box()["y"] + badge.bounding_box()["height"] < top
        expected = sum(3 in p["volumes"] for p in PEOPLE)
        assert page.locator(".st-key-ch_list button").count() == expected
        button = badge.get_by_role("button", name="Close Prisoner of Azkaban")
        button.hover()
        page.wait_for_timeout(300)
        style = "e => { const s = getComputedStyle(e); return [s.backgroundColor, s.borderTopWidth, s.boxShadow]; }"
        assert button.evaluate(style) == ["rgba(0, 0, 0, 0)", "0px", "none"]  # tło nie zakrywa książki pod kursorem
        close = badge.locator(".close").bounding_box()
        page.mouse.click(close["x"] + close["width"] - 7, close["y"] + 7)  # wystający róg krzyżyka też działa
        badge.wait_for(state="detached")
        page.locator(".st-key-ch_list button").nth(len(PEOPLE) - 1).wait_for()
        assert page.locator(".st-key-ch_side").bounding_box()["y"] == top  # układ nie skacze
        page.context.close()


def test_reduced_motion(open_characters):
    page = open_characters(reduced_motion="reduce")
    assert page.locator(".st-key-ch_graph .node").first.evaluate("e => getComputedStyle(e).transitionProperty") == "none"

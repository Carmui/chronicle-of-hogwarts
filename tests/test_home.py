"""Home: dane, obliczenia, stany strony i interakcje w przeglądarce."""

import json
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from km.components.bookshelf import MIN_CONTRAST, books, cover_colors, lighter
from km.components.house_vials import FULL, HEIGHT, INNER, summary, vials
from km.components.mini_map import (
    MAX_WIDTH,
    WIDTHS,
    label_box,
    label_width,
    map_data,
    overlap,
    place_labels,
    point_box,
    route_places,
)
from km.theme import COMMON, HOUSES, SEL_MENU, SEL_SCROLLER, contrast_ratio
from km.ui import plural
from tools.screenshot import open_page, scroll_width, wait_ready

ROOT = Path(__file__).resolve().parents[1]


def _items(name):
    return json.loads((ROOT / f"data/{name}.json").read_text(encoding="utf-8"))["items"]


VOLUMES = _items("volumes")
HOUSE_POINTS = _items("houses")
PLACES = _items("places")
PEOPLE = _items("characters")
ROUTE = route_places(PLACES)
PEOPLE_COUNT = f"{len(PEOPLE)} {plural(len(PEOPLE), 'character', 'characters')}"


# --- Dane ---------------------------------------------------------------------


def test_seven_volumes_and_four_houses():
    assert [volume["id"] for volume in VOLUMES] == [1, 2, 3, 4, 5, 6, 7]
    assert [volume["chapters"] for volume in VOLUMES] == [17, 18, 22, 37, 38, 30, 36]
    assert all(volume["title"].endswith(volume["short_title"]) for volume in VOLUMES)
    assert {house["id"] for house in HOUSE_POINTS} == set(HOUSES)


# --- Półka --------------------------------------------------------------------


def test_books_have_order_label_and_two_lines():
    volumes = [
        {"id": 2, "short_title": "Three words here", "chapters": 22},
        {"id": 1, "short_title": "Goblet of Fire", "chapters": 37},
    ]
    first, second = books(volumes, ["red", "blue"])
    assert first == {"id": 1, "chapters": 37, "noun": "chapters", "lines": ["Goblet", "of Fire"], "label": "Goblet of Fire, 37 chapters", "color": "red"}
    assert second["lines"] == ["Three", "words here"] and second["label"].endswith("22 chapters")


@pytest.mark.parametrize("house", HOUSES.values(), ids=lambda house: house.key)
def test_covers_are_readable_and_neighbours_differ(house):
    colors = cover_colors(house)
    assert {house.t, house.d, house.dd, lighter(house.t)} == set(colors)
    assert all(contrast_ratio(COMMON["on_dark"], color) >= MIN_CONTRAST for color in colors)
    shelf = [book["color"] for book in books(VOLUMES, colors)]
    assert all({a, b} != {house.t, lighter(house.t)} and a != b for a, b in zip(shelf, shelf[1:]))


# --- Punkty domów -------------------------------------------------------------


def test_liquid_is_proportional_and_sorted():
    houses = [
        {"id": "gryffindor", "points": 0},
        {"id": "slytherin", "points": FULL},
        {"id": "ravenclaw", "points": 250},
        {"id": "hufflepuff", "points": 900},
    ]
    result = vials(houses)
    assert [item["name"] for item in result] == ["Hufflepuff", "Slytherin", "Ravenclaw", "Gryffindor"]
    assert [item["level"] for item in result] == [INNER, INNER, INNER / 2, 0]
    for item in vials(HOUSE_POINTS):
        assert item["level"] == pytest.approx(INNER * item["points"] / FULL, abs=0.01)
    assert summary(result) == "House points: Hufflepuff 900, Slytherin 500, Ravenclaw 250, Gryffindor 0"


# --- Mini mapa ----------------------------------------------------------------


def _collisions(places, settings, width):
    """Pary, w których etykieta nachodzi na inną etykietę albo na punkt."""
    boxes = {p["id"]: label_box(p, *settings[p["id"]], width) for p in places}
    points = {p["id"]: point_box(p, width) for p in places}
    ids = list(boxes)
    labels = [(a, b) for i, a in enumerate(ids) for b in ids[i + 1 :] if overlap(boxes[a], boxes[b])]
    return labels + [(a, b) for a in ids for b in ids if overlap(boxes[a], points[b])]


def test_labels_do_not_overlap():
    settings = place_labels(ROUTE)
    for width in range(WIDTHS[0], MAX_WIDTH + 1, 5):
        assert _collisions(ROUTE, settings, width) == []


def test_label_settings_from_data_win_when_they_fit():
    settings = place_labels(ROUTE)
    places = [{**p, "label_side": settings[p["id"]][0], "label_dy": settings[p["id"]][1]} for p in ROUTE]
    assert place_labels(places) == settings
    alone = {**ROUTE[0], "label_side": "left", "label_dy": -3}
    assert place_labels([alone]) == {alone["id"]: ("left", -3)}


def test_map_shows_all_places_from_north():
    data = map_data([], PLACES)
    names = [place["name"] for place in data["places"]]
    assert set(names) == {p["name"] for p in ROUTE}
    latitude = {p["name"]: p["lat"] for p in PLACES}
    assert names == sorted(names, key=latitude.get, reverse=True)
    first = next(p for p in data["places"] if p["id"] == ROUTE[0]["id"])
    assert data["route"].startswith(f"M{first['x']} {first['y']}L") and data["route"].count("L") == len(ROUTE) - 1
    assert map_data([], [])["places"] == [] and map_data([], [])["route"] == ""


# --- AppTest ------------------------------------------------------------------


@pytest.fixture
def home_app():
    def start(**state):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15)
        for key, value in state.items():
            at.session_state[key] = value
        at.run()
        assert not at.exception and not at.error
        return at

    return start


def _component(at, name):
    return next(json.loads(c.proto.json) for c in at.get("bidi_component") if c.proto.component_name == name)


def _html(at):
    return "\n".join(element.proto.body for element in at.html)


def _drawer_numbers(at):
    return [drawer["count"] for drawer in _component(at, "km_drawers")["drawers"]]


def _edit(data_dir, name, change):
    path = data_dir / f"{name}.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    change(raw)
    path.write_text(json.dumps(raw), encoding="utf-8")


def test_default_view(home_app):
    at = home_app()
    assert _drawer_numbers(at) == [len(PEOPLE), len(_items("spells")) + len(_items("potions")), len(PLACES)]
    assert _component(at, "km_bookshelf")["selected"] is None
    assert "The thicker the book" in _html(at)
    assert "Sample data, a full vial is 500 points" in _html(at)


def test_volume_filter_changes_numbers(home_app, data_dir):
    """Zaklęcie liczy się przy użyciach > 0, a postać i eliksir przy tomie na liście."""

    def spells(raw):
        for spell in raw["items"]:
            spell["uses_by_volume"] = [0] * 7
        raw["items"][0]["uses_by_volume"] = [0, 0, 5, 0, 0, 0, 0]
        raw["items"][1]["uses_by_volume"] = [3, 1, 0, 0, 0, 0, 0]

    def potions(raw):
        for potion in raw["items"]:
            potion["volumes"] = []
        raw["items"][0]["volumes"] = [2, 3]
        raw["items"][1]["volumes"] = [6]

    _edit(data_dir, "spells", spells)
    _edit(data_dir, "potions", potions)
    people = {volume: sum(volume in person["volumes"] for person in PEOPLE) for volume in range(1, 8)}
    for volume, magic in ((1, 1), (2, 2), (3, 2), (6, 1), (7, 0)):
        assert _drawer_numbers(home_app(volume=volume)) == [people[volume], magic, len(PLACES)]


def test_selected_volume_is_named_above_the_shelf(home_app):
    at = home_app(volume=4)
    assert "characters, spells and potions from <strong>Goblet of Fire</strong>" in _html(at)
    assert "The thicker the book" not in _html(at)
    assert _component(at, "km_bookshelf")["selected"] == 4


def test_sample_note_depends_on_meta(home_app, data_dir):
    _edit(data_dir, "houses", lambda raw: raw["meta"].update(is_sample=False))
    html = _html(home_app())
    assert "Sample data" not in html and "A full vial is 500 points" in html


def _results(at):
    return [button.key.removeprefix("ho_result_") for button in at.button if button.key.startswith("ho_result_")]


@pytest.mark.parametrize("query", ("herm", "HERMIONE", "Hermióne", "  hermione "))
def test_search_finds_hermione(home_app, query):
    at = home_app()
    at.text_input(key="ho_search").input(query).run()
    assert _results(at)[0] == "character_hermione-granger"


def test_search_results_limit_types_and_empty(home_app):
    at = home_app()
    search = at.text_input(key="ho_search")
    search.input("a").run()
    assert len(_results(at)) == 8
    search.input("living death").run()
    assert "potion_draught-of-living-death" in _results(at)
    search.input("lumos").run()
    assert _results(at)[0] == "spell_lumos"
    search.input("qqq").run()
    assert _results(at) == [] and "No such character or spell" in _html(at)
    search.input("   ").run()
    assert _results(at) == [] and "No such character" not in _html(at)


def test_search_skips_spells_outside_the_volume(home_app, data_dir):
    def spells(raw):
        raw["items"] = [s for s in raw["items"] if s["id"] == "lumos"]
        raw["items"][0]["uses_by_volume"] = [0, 2, 0, 0, 0, 0, 0]

    _edit(data_dir, "spells", spells)
    for volume, results in ((None, ["spell_lumos"]), (2, ["spell_lumos"]), (3, [])):
        at = home_app(volume=volume)
        at.text_input(key="ho_search").input("lumos").run()
        assert _results(at) == results
        assert ("No such character or spell" in _html(at)) == (not results)


@pytest.mark.parametrize(
    ("query", "result", "key", "value"),
    [
        ("draco", "character_draco-malfoy", "character_id", "draco-malfoy"),
        ("accio", "spell_accio", "spell_id", "accio"),
        ("felix", "potion_felix-felicis", "spell_id", "potion:felix-felicis"),
    ],
)
def test_result_sets_the_shared_key(home_app, query, result, key, value):
    at = home_app()
    at.text_input(key="ho_search").input(query).run()
    at.button(key=f"ho_result_{result}").click().run()
    assert not at.exception
    assert at.session_state[key] == value


# --- Przeglądarka -------------------------------------------------------------


@pytest.fixture
def open_home(browser, app_url):
    """Otwiera Stronę główną w osobnej sesji. Błędy konsoli przerywają test na końcu."""
    contexts, messages = [], []

    def opener(house="gryffindor", width=1600, **options):
        context = browser.new_context(viewport={"width": width, "height": 1000}, **options)
        contexts.append(context)
        page = context.new_page()
        page.on("console", lambda m: messages.append(m.text)
                if m.type in ("error", "warning") and "/_stcore/" not in m.location["url"] else None)  # fmt: skip
        page.on("pageerror", lambda error: messages.append(str(error)))
        open_page(page, app_url, "home", house)
        page.locator(".st-key-ho_map .row").first.wait_for()
        return page

    yield opener
    for context in contexts:
        context.close()
    assert messages == []


def _books(page):
    return page.locator(".st-key-ho_books .book")


def _wait_volume(page, number):
    """Czeka, aż półka i szuflady pokażą tom (albo brak filtra)."""
    people = len(PEOPLE) if number is None else sum(number in person["volumes"] for person in PEOPLE)
    page.locator(".st-key-ho_drawers .label strong").first.get_by_text(str(people), exact=True).wait_for()
    pressed = page.locator('.st-key-ho_books .book[aria-pressed="true"]')
    if number is None:
        pressed.wait_for(state="detached")
    else:
        page.locator(f'.st-key-ho_books .book[data-id="{number}"][aria-pressed="true"]').wait_for()
    wait_ready(page)


@pytest.mark.parametrize("width", (1280, 1600))
def test_spine_widths_and_heights(open_home, width):
    page = open_home(width=width)
    boxes = [book.bounding_box() for book in _books(page).all()]
    widths = [box["width"] for box in boxes]
    assert max(widths) / min(widths) == pytest.approx(38 / 17, rel=0.02)
    for box, volume in zip(boxes, VOLUMES, strict=True):
        assert box["width"] / volume["chapters"] == pytest.approx(widths[0] / 17, rel=0.02)
    assert len({round(box["height"], 1) for box in boxes}) == 1
    assert 197 <= boxes[0]["height"] <= 270
    assert [b["x"] - a["x"] - a["width"] for a, b in zip(boxes, boxes[1:])] == pytest.approx([5] * 6, abs=0.1)
    content, vial = (page.locator(s).bounding_box() for s in (".st-key-ho_books", ".st-key-ho_books .vial"))
    assert vial["x"] + vial["width"] <= content["x"] + content["width"]
    inside = "all => all.every((e) => e.scrollWidth <= e.clientWidth)"
    assert _books(page).evaluate_all(inside)


def test_pick_opens_the_book_and_second_click_closes_it(open_home):
    page = open_home("slytherin")
    top = page.locator(".st-key-ho_books").bounding_box()["y"]
    book = _books(page).nth(3)
    closed = book.bounding_box()["width"]
    assert not book.locator(".open").is_visible()
    book.click()
    _wait_volume(page, 4)
    page.mouse.move(5, 500)
    page.wait_for_timeout(400)  # otwieranie trwa 300 ms
    assert book.locator(".open").inner_text().split() == "Book 4 Goblet of Fire 37 chapters".split()
    opened = book.locator(".open").bounding_box()
    assert opened["height"] == pytest.approx(_books(page).nth(0).bounding_box()["height"], abs=0.5)
    assert 240 <= opened["width"] <= 316
    assert page.locator(".st-key-ho_books").bounding_box()["y"] == top  # półka nie skacze
    _books(page).nth(0).click()  # otwarcie innego tomu zamyka poprzedni
    _wait_volume(page, 1)
    book.locator(".open").wait_for(state="hidden")
    _books(page).nth(0).locator(".close").click()
    _wait_volume(page, None)
    page.wait_for_timeout(400)
    assert book.bounding_box()["width"] == pytest.approx(closed, abs=0.5)


@pytest.mark.parametrize("width", (1280, 1440, 1600, 1920))
def test_open_book_texts_fit(open_home, width):
    """Tytuł mieści się na stronie, a grzbiety zwężone przez otwartą książkę mieszczą swoje tytuły."""
    page = open_home(width=width)
    for number in range(1, 8):
        _books(page).nth(number - 1).click()
        _wait_volume(page, number)
        page.wait_for_timeout(400)
        too_wide = _books(page).evaluate_all(
            """all => all.flatMap((book) => {
              const open = book.ariaPressed === 'true';
              const pairs = open ? [...book.querySelectorAll('.page > span')].map((e) => [e, e.parentElement])
                : [[book.querySelector('.title'), book]];
              return pairs.filter(([e, box]) => e.getBoundingClientRect().width > box.getBoundingClientRect().width)
                .map(([e]) => e.textContent);
            })"""
        )
        assert too_wide == [], f"otwarty tom {number}"


FOCUSED = """() => { let e = document.activeElement;
  while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement; return e?.ariaLabel ?? e?.textContent; }"""


def test_shelf_with_keyboard_only(open_home):
    page = open_home()
    page.locator(".st-key-ho_search input").focus()
    page.keyboard.press("Tab")
    assert page.evaluate(FOCUSED) == "Philosopher's Stone, 17 chapters"
    page.keyboard.press("ArrowLeft")  # na końcu półki nic się nie dzieje
    for _ in range(3):
        page.keyboard.press("ArrowRight")
    assert page.evaluate(FOCUSED) == "Goblet of Fire, 37 chapters"
    style = "e => { const s = getComputedStyle(e); return [s.outlineStyle, s.outlineWidth, s.outlineOffset, s.outlineColor]; }"
    assert _books(page).nth(3).evaluate(style) == ["solid", "2px", "2px", "rgb(163, 38, 42)"]
    page.keyboard.press("Enter")
    _wait_volume(page, 4)
    assert page.evaluate(FOCUSED) == "Goblet of Fire, 37 chapters"  # fokus zostaje na książce
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Space")
    _wait_volume(page, 5)
    page.keyboard.press("Space")
    _wait_volume(page, None)
    page.keyboard.press("Tab")  # cała półka to jeden przystanek, dalej są szuflady
    assert page.evaluate(FOCUSED) == f"Characters: {PEOPLE_COUNT}"


def test_volume_survives_other_page(open_home):
    page = open_home("hufflepuff")
    _books(page).nth(4).click()
    _wait_volume(page, 5)
    page.locator(SEL_MENU).get_by_role("link", name="Characters").click()
    page.wait_for_url("**/characters?house=hufflepuff")
    page.get_by_role("button", name="Close Order of the Phoenix").wait_for()
    wait_ready(page)
    page.locator(SEL_MENU).get_by_role("link", name="Home").click()
    _wait_volume(page, 5)


@pytest.mark.parametrize("house", HOUSES)
def test_liquid_colors_do_not_follow_the_theme(open_home, house):
    page = open_home(house)
    group = page.locator(".st-key-ho_vials .vials")
    assert group.get_attribute("role") == "img"
    assert group.get_attribute("aria-label") == summary(vials(HOUSE_POINTS))
    drawn = group.locator(".vial").evaluate_all(
        """all => all.map((e) => [e.querySelector('.name').textContent, Number(e.querySelector('.points').textContent),
          e.querySelector('.liquid').getAttribute('fill'),
          e.querySelector('.liquid').getBoundingClientRect().height / e.querySelector('svg').getBoundingClientRect().height])"""
    )
    expected = [[v["name"], v["points"], v["color"], pytest.approx(v["level"] / HEIGHT, abs=0.002)] for v in vials(HOUSE_POINTS)]
    assert drawn == expected
    assert ["Gryffindor", "#A3262A"] in [[row[0], row[2]] for row in drawn]


@pytest.mark.parametrize(
    ("index", "path", "key"), [(0, "characters", None), (1, "spells", "Enter"), (2, "map", "Space")]
)
def test_drawers_open_their_pages(open_home, index, path, key):
    page = open_home("slytherin")
    drawer = page.locator(".st-key-ho_drawers .drawer").nth(index)
    front = drawer.locator(".front")
    closed = front.bounding_box()["y"]
    if key:
        drawer.focus()
        page.keyboard.press("Shift")  # fokus z klawiatury
    else:
        drawer.hover()
    page.wait_for_timeout(300)
    assert front.bounding_box()["y"] == pytest.approx(closed + 12, abs=0.5)
    page.keyboard.press(key) if key else drawer.click()
    page.wait_for_url(f"**/{path}?house=slytherin")


@pytest.mark.parametrize("width", (390, 760, 1280, 1600))
def test_drawer_labels_fit(open_home, width):
    page = open_home(width=width)
    names = [drawer.get_attribute("aria-label") for drawer in page.locator(".drawer").all()]
    assert names[0] == f"Characters: {PEOPLE_COUNT}" and len(names) == 3
    fits = """all => all.every((e) => { const a = e.querySelector('.label').getBoundingClientRect(), b = e.getBoundingClientRect();
      return a.left - 4 >= b.left && a.right + 4 <= b.right; })"""
    assert page.locator(".drawer").evaluate_all(fits)


@pytest.mark.parametrize("action", ("click", "Enter", "Space"))
def test_envelope_opens_the_quiz(open_home, action):
    page = open_home("ravenclaw")
    seal = page.get_by_role("button", name="Break the seal and start the quiz")
    if action == "click":
        seal.click()
    else:
        seal.focus()
        page.keyboard.press(action)
    page.wait_for_url("**/sorting-hat?house=ravenclaw")


def test_search_opens_hermione(open_home):
    page = open_home("slytherin")
    page.locator(".st-key-ho_search input").press_sequentially("draco")  # wyniki pojawiają się w trakcie pisania
    page.get_by_role("button", name=re.compile("^Draco Malfoy")).click()
    page.wait_for_url("**/characters?house=slytherin")
    page.locator(".st-key-ch_card h2").get_by_text("Draco Malfoy", exact=True).wait_for()
    wait_ready(page)
    page.locator(SEL_MENU).get_by_role("link", name="Home").click()
    field = page.locator(".st-key-ho_search input")
    field.wait_for()
    wait_ready(page)
    assert field.input_value() == ""
    field.press_sequentially("herm")
    result = page.get_by_role("button", name=re.compile("^Hermione Granger"))
    result.wait_for()
    assert result.evaluate("e => getComputedStyle(e, '::after').content") == '"Character"'
    wait_ready(page)
    page.keyboard.press("Tab")
    assert page.evaluate(FOCUSED).startswith("Hermione Granger")
    page.keyboard.press("Enter")
    page.wait_for_url("**/characters?house=slytherin")
    page.locator(".st-key-ch_card h2").get_by_text("Hermione Granger", exact=True).wait_for()


@pytest.mark.parametrize(("query", "name"), [("lumos", "Lumos"), ("felix", "Felix Felicis")])
def test_spell_result_opens_spells(open_home, query, name):
    page = open_home()
    page.locator(".st-key-ho_search input").press_sequentially(query)
    page.get_by_role("button", name=re.compile(f"^{name}")).first.click()
    page.wait_for_url("**/spells?house=gryffindor")


def test_search_without_results(open_home):
    page = open_home()
    page.locator(".st-key-ho_search input").press_sequentially("qqq")
    page.get_by_text("No such character or spell").wait_for()


@pytest.mark.parametrize(("selector", "key"), [(".point", None), (".row", None), (".point", "Enter"), (".row", "Space")])
def test_place_opens_the_map(open_home, selector, key):
    page = open_home("hufflepuff")
    button = page.locator(f'.st-key-ho_map {selector}[data-id="oxford"]')
    assert button.get_attribute("aria-label") == "Oxford, grand staircase"
    if key:
        button.focus()
        page.keyboard.press("Shift")  # fokus z klawiatury, więc obrys jest widoczny
        style = "e => [getComputedStyle(e).outlineWidth, getComputedStyle(e).outlineColor]"
        assert button.evaluate(style) == ["2px", "rgb(246, 239, 221)"]  # `on_dark` na ciemnym panelu
        page.keyboard.press(key)
    else:
        button.click()
    page.wait_for_url("**/map?house=hufflepuff")


def test_place_id_is_set(home_app, monkeypatch):
    """Komponentu nie da się kliknąć w AppTest, więc udajemy jego wynik."""
    monkeypatch.setattr("km.components.mini_map.mini_map", lambda *args, **kwargs: "durham")
    assert home_app().session_state["place_id"] == "durham"


@pytest.mark.parametrize("width", (1280, 1600))
def test_map_labels_in_browser(open_home, width):
    page = open_home(width=width)
    labels = page.locator(".st-key-ho_map .label")
    boxes = [(b["x"], b["y"], b["x"] + b["width"], b["y"] + b["height"]) for b in (e.bounding_box() for e in labels.all())]
    points = [(b["x"] + 5, b["y"] + 5, b["x"] + 15, b["y"] + 15)
              for b in (e.bounding_box() for e in page.locator(".st-key-ho_map .point").all())]  # fmt: skip
    assert len(boxes) == len(points) == len(ROUTE)
    for i, (box, name) in enumerate(zip(boxes, labels.all_inner_texts(), strict=True)):
        assert box[2] - box[0] <= label_width(name)  # szacunek w Pythonie nie jest za mały
        assert box[2] <= width
        assert not any(overlap(box, other) for other in boxes[i + 1 :] + points)


@pytest.mark.parametrize("width", (390, 700, 900, 1279, 1280, 1439, 1440, 1600))
def test_layout_follows_the_window(open_home, width):
    page = open_home(width=width)
    assert scroll_width(page) <= width
    content, panel = (page.locator(f".st-key-ho_{name}").bounding_box() for name in ("content", "panel"))
    assert panel["x"] + panel["width"] == pytest.approx(width, abs=0.5)
    hint, spine = page.locator(".st-key-ho_shelf_top p").bounding_box(), _books(page).first.bounding_box()
    assert hint["y"] + hint["height"] <= spine["y"]  # książki nie zasłaniają podpowiedzi
    if width < 1280:
        assert panel["x"] == 0 and panel["y"] >= content["y"] + content["height"]
        return
    assert panel["width"] == (510 if width >= 1440 else 420)
    assert panel["y"] == 76 and panel["y"] + panel["height"] >= 1000
    assert panel["height"] == pytest.approx(content["height"], abs=0.5)
    points, envelope = (page.locator(s).bounding_box() for s in (".st-key-ho_points", ".st-key-ho_envelope .stack"))
    assert points["y"] + points["height"] == pytest.approx(envelope["y"] + envelope["height"], abs=1)
    assert page.locator(".st-key-ho_top h1").bounding_box()["height"] < 60  # tytuł w jednym wierszu


@pytest.mark.parametrize("size", ((1280, 880), (1440, 880), (1920, 911), (1920, 945), (1920, 1080)))
def test_page_fits_without_vertical_scrolling(open_home, size):
    page = open_home(width=size[0])
    page.set_viewport_size({"width": size[0], "height": size[1]})
    _books(page).nth(3).click()
    _wait_volume(page, 4)  # otwarta książka też nie może wydłużyć strony
    page.wait_for_function(
        "s => { const e = document.querySelector(s); return e.scrollHeight <= e.clientHeight; }", arg=SEL_SCROLLER, timeout=5000
    )


def test_reduced_motion(open_home):
    page = open_home(reduced_motion="reduce")
    assert _books(page).first.evaluate("e => getComputedStyle(e).transitionProperty") == "none"

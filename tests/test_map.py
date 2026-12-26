"""Map of Places: dane, etykiety, trasa, panel ze zdjęciem, filtr części filmu i przeglądarka."""

import json
import math
import re
import shutil
from html import escape
from itertools import combinations
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from km.components.parchment_map import label_box, label_width, map_data, point_box
from km.geo import BOX
from km.theme import HOUSES, SEL_MENU, SEL_SCROLLER
from tools.screenshot import open_page, scroll_width, serve, wait_ready

ROOT = Path(__file__).resolve().parents[1]
PLACES = json.loads((ROOT / "data/places.json").read_text(encoding="utf-8"))["items"]
BY_ID = {place["id"]: place for place in PLACES}
ROUTE = [p["id"] for p in sorted((p for p in PLACES if p["route_order"]), key=lambda p: p["route_order"])]
SIZES = ((1280, 880), (1600, 900), (1920, 911))
FILMS = {"london": ["1", "7.2"], "glenfinnan": ["2", "3"], "malham-cove": ["7.1"]}


def _write_films(folder, extra=0):
    """Dane testowe: części filmu i dodatkowe przystanki trasy."""
    path = folder / "places.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    for item in raw["items"]:
        item["films"] = FILMS.get(item["id"], [])
    for number in range(extra):
        raw["items"].append({
            **raw["items"][0], "id": f"dodatkowe-{number}", "name": f"Dodatkowe {number}",
            "lat": 52.5 + number / 5, "lon": -4.0, "route_order": 10 + number, "films": [],
        })  # fmt: skip
    path.write_text(json.dumps(raw), encoding="utf-8")


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


# --- Dane i obliczenia --------------------------------------------------------


def test_places_are_complete():
    assert len(PLACES) >= 9 and [BY_ID[stop]["route_order"] for stop in ROUTE] == list(range(1, len(ROUTE) + 1))
    for place in PLACES:
        assert place["in_film"] and place["on_site"] and place["films"], place["id"]
        assert place["source"] != "to be verified", place["id"]


def test_every_photo_is_small_and_has_a_free_licence():
    files = {path.name for path in (ROOT / "static/places").iterdir()}
    assert files == {place["photo"] for place in PLACES}
    for place in PLACES:
        content = (ROOT / "static/places" / place["photo"]).read_bytes()
        assert content[:3] == b"\xff\xd8\xff" and len(content) <= 300 * 1024, place["id"]
        assert re.fullmatch(r"CC0 1\.0|CC BY(-SA)? \d\.\d|Public domain", place["photo_license"]), place["id"]
        assert place["photo_author"] and place["photo_alt"], place["id"]
        assert place["photo_url"].startswith("https://commons.wikimedia.org/wiki/File:"), place["id"]


@pytest.mark.parametrize("height", (880, 900, 911, 1000))
@pytest.mark.parametrize("selected", (None, *BY_ID))
def test_labels_do_not_collide(height, selected):
    scale = (height - 76) / BOX[1]  # od 1280 px szerokości mapa wypełnia wysokość okna
    labels = {p["id"]: label_box(p, scale, p["id"] == selected) for p in PLACES}
    points = {p["id"]: point_box(p, scale) for p in PLACES}
    assert [(a, b) for a, b in combinations(labels, 2) if _overlap(labels[a], labels[b])] == []
    assert [(a, b) for a in labels for b in points if _overlap(labels[a], points[b])] == []


def test_map_data_numbers_dimming_and_summary():
    orders = {"durham": 5, "london": 9}
    places = [{**p, "films": FILMS.get(p["id"], []), "route_order": orders.get(p["id"])} for p in PLACES]
    data = map_data([], places, "durham", "7.2")
    points = {p["id"]: p for p in data["places"]}
    assert (points["durham"]["stop"], points["london"]["stop"], points["oxford"]["stop"]) == (1, 2, None)
    assert [p["id"] for p in data["places"] if not p["dim"]] == ["london"]
    assert data["summary"] == "Sightseeing route: Durham, London. Places from film 7.2: London."
    assert not any(p["dim"] for p in map_data([], places, "durham", None)["places"])


# --- AppTest ------------------------------------------------------------------


@pytest.fixture
def map_app():
    def start(**state):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        for key, value in state.items():
            at.session_state[key] = value
        at.switch_page("views/map.py").run()
        assert not at.exception and not at.error
        return at

    return start


def _map(at):
    return next(json.loads(c.proto.json) for c in at.get("bidi_component")
                if c.proto.component_name == "km_parchment_map")  # fmt: skip


def _html(at):
    return " ".join(element.proto.body for element in at.html)


def _keys(at):
    return {button.key for button in at.button}


def _assert_place(at, place_id):
    """Mapa i panel pokazują to samo miejsce."""
    html, place = _html(at), BY_ID[place_id]
    assert _map(at)["selected"] == place_id
    assert f'<p class="role">{escape(place["role"][0].upper() + place["role"][1:])}</p>' in html
    assert all(text in html for text in (f"<h2>{place['name']}</h2>", escape(place["in_film"]), escape(place["on_site"])))
    assert f'src="app/static/places/{place["photo"]}"' in html and escape(place["photo_alt"]) in html
    for text, url in (("photo_author", "photo_url"), ("photo_license", "photo_license_url")):
        assert f'<a href="{escape(place[url])}" target="_blank" rel="noopener">{escape(place[text])}</a>' in html


def test_default_view_opens_the_first_stop(map_app):
    at = map_app()
    _assert_place(at, ROUTE[0])
    stops = {p["id"]: p["stop"] for p in _map(at)["places"]}
    assert stops == dict.fromkeys(BY_ID) | {stop: number for number, stop in enumerate(ROUTE, start=1)}
    assert "Film locations and the route linking them" in _html(at)


@pytest.mark.parametrize("place_id", BY_ID)
def test_panel_shows_the_place(map_app, place_id):
    _assert_place(map_app(place_id=place_id), place_id)


def test_unknown_place_opens_the_first_stop(map_app):
    _assert_place(map_app(place_id="nie-ma"), ROUTE[0])


def test_missing_photo_and_text_leave_no_empty_parts(map_app, data_dir):
    path = data_dir / "places.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    item = next(item for item in raw["items"] if item["id"] == "durham")
    item.update({field: None for field in item if field.startswith("photo")} | {"on_site": None, "source": "to be verified"})
    path.write_text(json.dumps(raw), encoding="utf-8")
    html = _html(map_app(place_id="durham"))
    assert "<h2>Durham</h2>" in html and "In the film" in html
    assert "<img" not in html and "Fot." not in html and "On site" not in html and "None" not in html


def test_place_survives_another_page(map_app):
    at = map_app(place_id="oxford")
    at.switch_page("views/quiz.py").run()
    at.switch_page("views/map.py").run()
    _assert_place(at, "oxford")


def test_film_filter(map_app, data_dir):
    _write_films(data_dir)
    at = map_app()
    pills = [button.label for button in at.button if button.key.startswith("km_pill_ma_film_")]
    assert pills == ["All", "1", "2", "3", "7.1", "7.2"] and ">Film<" in _html(at)
    at.button(key="km_pill_ma_film_7.2").click().run()
    assert [p["id"] for p in _map(at)["places"] if not p["dim"]] == ["london"]
    at.button(key="km_pill_ma_film_all").click().run()
    assert not any(p["dim"] for p in _map(at)["places"])


def test_film_filter_disappears_without_films(map_app, data_dir):
    path = data_dir / "places.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    for item in raw["items"]:
        item["films"] = []
    path.write_text(json.dumps(raw), encoding="utf-8")
    at = map_app(ma_film="3")  # wybór sprzed zmiany danych
    assert not any(key.startswith("km_pill_ma_film") for key in _keys(at)) and ">Film<" not in _html(at)
    assert not any(p["dim"] for p in _map(at)["places"])


# --- Przeglądarka -------------------------------------------------------------


@pytest.fixture(scope="module")
def films_url(tmp_path_factory):
    folder = tmp_path_factory.mktemp("films") / "data"
    shutil.copytree(ROOT / "data", folder)
    _write_films(folder, extra=4)
    with serve(env={"KM_DATA_DIR": str(folder)}) as url:
        yield url


@pytest.fixture
def open_map(browser, app_url):
    """Otwiera stronę w osobnej sesji. Błędy konsoli przerywają test na końcu."""
    contexts, messages = [], []

    def opener(house="gryffindor", size=(1280, 880), url=app_url, name="map", **options):
        context = browser.new_context(viewport={"width": size[0], "height": size[1]}, **options)
        contexts.append(context)
        page = context.new_page()
        page.on("console", lambda m: messages.append(m.text)
                if m.type in ("error", "warning") and "/_stcore/" not in m.location["url"] else None)  # fmt: skip
        page.on("pageerror", lambda error: messages.append(str(error)))
        open_page(page, url, name, house)
        if name == "map":
            page.locator(".st-key-ma_map .feet g").first.wait_for(state="attached")
        return page

    yield opener
    for context in contexts:
        context.close()
    assert messages == []


def _point(page, place_id):
    return page.locator(f'.st-key-ma_map button[data-id="{place_id}"]')


def _wait_place(page, place_id):
    page.locator(".st-key-ma_panel h2").get_by_text(BY_ID[place_id]["name"], exact=True).wait_for()
    page.locator(f'.st-key-ma_map button[data-id="{place_id}"][aria-pressed="true"]').wait_for()
    wait_ready(page)
    assert page.locator('.st-key-ma_map [aria-pressed="true"]').count() == 1


# Zdjęcie jest wczytane, a tekst kończy się przed dolną krawędzią panelu.
PANEL = """(panel) => {
  const image = panel.querySelector('img'), text = [...panel.querySelectorAll('p')].at(-1).getBoundingClientRect();
  const box = panel.getBoundingClientRect(), print = panel.querySelector('.print').getBoundingClientRect();
  return { loaded: image.complete && image.naturalWidth === 960, left: box.bottom - text.bottom,
    inside: print.left > box.left && print.right < box.right && panel.scrollWidth <= panel.clientWidth };
}"""


FITS = "s => { const e = document.querySelector(s); return e.scrollHeight <= e.clientHeight; }"

FOCUSED = """() => { let e = document.activeElement;
  while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement; return e?.ariaLabel ?? e?.textContent; }"""

# Położenie śladów, punktów i etykiet względem okna.
GEOMETRY = """(map) => {
  const rect = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const buttons = [...map.querySelectorAll('.point')];
  return {
    map: rect(map),
    points: Object.fromEntries(buttons.map((b) => [b.dataset.id, rect(b)])),
    labels: Object.fromEntries(buttons.map((b) => [b.dataset.id, rect(b.querySelector('.label'))])),
    feet: [...map.querySelectorAll('.feet g')].map((g) => {
      const m = g.getScreenCTM(); return [m.e, m.f, Math.atan2(m.b, m.a) * 180 / Math.PI]; }),
  };
}"""


def _geometry(page):
    return page.locator(".st-key-ma_map .map").evaluate(GEOMETRY)


def _assert_map(page):
    """Etykiety mieszczą się na mapie i nie kolidują, a ślady omijają koła."""
    found = _geometry(page)
    labels, points = found["labels"], found["points"]
    assert [(a, b) for a, b in combinations(labels, 2) if _overlap(labels[a], labels[b])] == []
    assert [(a, b) for a in labels for b in points if _overlap(labels[a], points[b])] == []
    left, top, right, bottom = found["map"]
    assert all(box[0] >= left and box[1] >= top and box[2] <= right and box[3] <= bottom for box in labels.values())
    centers = [((box[0] + box[2]) / 2, (box[1] + box[3]) / 2) for box in points.values()]
    assert all(((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 >= 18 for x, y, _ in found["feet"] for cx, cy in centers)


@pytest.mark.parametrize("size", SIZES)
def test_everything_fits_with_every_place(open_map, size):
    page = open_map(size=size)

    for place_id in BY_ID:
        _point(page, place_id).click()
        _wait_place(page, place_id)
        page.wait_for_function("() => document.querySelector('.st-key-ma_panel img').complete")
        assert page.evaluate(FITS, SEL_SCROLLER) and scroll_width(page) <= size[0]
        panel = page.locator(".st-key-ma_panel").evaluate(PANEL)
        assert panel["loaded"] and panel["inside"] and panel["left"] >= 16, place_id
        _assert_map(page)


@pytest.mark.parametrize("size", SIZES)
def test_layout_matches_the_mockup(open_map, size):
    page = open_map(size=size)
    side = 520 if size[0] >= 1536 else 420
    sea, land = (page.locator(f".st-key-ma_map {s}").bounding_box() for s in (".map", ".land-box"))
    assert sea == {"x": 0, "y": 76, "width": size[0] - side, "height": size[1] - 76}
    assert land["height"] == pytest.approx(sea["height"], abs=1)
    panel = page.locator(".st-key-ma_panel").bounding_box()
    assert panel == {"x": size[0] - side, "y": 76, "width": side, "height": size[1] - 76}
    title = page.locator(".km-page-header h1").bounding_box()
    assert (title["x"], title["y"]) == (40, 108) and title["height"] < 60
    expected = {1280: (718, 742), 1920: (981, 767)}.get(size[0])  # London na makiecie
    if expected:
        box = _point(page, "london").bounding_box()
        assert (box["x"] + 13, box["y"] + 13) == pytest.approx(expected, abs=2)


@pytest.mark.parametrize("size", (*SIZES, (1280, 1000), (1440, 1100), (1535, 1200), (1536, 1200), (1600, 1000)))
def test_title_does_not_cover_the_land(open_map, size):
    page = open_map(size=size)
    covered = page.evaluate("""() => {
      const lines = [...document.querySelectorAll('.km-page-header :is(h1, p)')].flatMap((e) => {
        const range = document.createRange(); range.selectNodeContents(e); return [...range.getClientRects()]; });
      let root = document.querySelector('.st-key-ma_map');
      root = [root, ...root.querySelectorAll('*')].find((e) => e.shadowRoot)?.shadowRoot ?? root;
      // Bez wysepek mniejszych od litery.
      const paths = [...root.querySelectorAll('.land path')].filter((p) => p.getBBox().width > 8);
      return paths.length > 5 && lines.some((r) => {
        for (let x = r.left; x <= r.right; x += 4) for (let y = r.top; y <= r.bottom; y += 4)
          if (paths.some((p) => p.isPointInFill(new DOMPoint(x, y).matrixTransform(p.getScreenCTM().inverse())))) return true;
        return false; });
    }""")
    assert not covered and page.locator(".st-key-ma_map .land path").count() > 5


def test_label_width_estimate_is_safe(open_map):
    page = open_map()
    for place_id, box in _geometry(page)["labels"].items():
        assert box[2] - box[0] <= label_width(BY_ID[place_id]["name"])


def test_feet_lead_from_stop_to_stop(open_map):
    page = open_map(size=(1920, 911))
    found = _geometry(page)
    centers = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b in (found["points"][stop] for stop in ROUTE)]
    feet = iter(found["feet"])
    total = 0
    for (ax, ay), (bx, by) in zip(centers, centers[1:]):
        length = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
        count = max(1, round((length - 41) / 15) + 1)
        total += count
        for _ in range(count):
            x, y, angle = next(feet)
            along = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / length
            side = ((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / length
            assert 0 < along < length and abs(side) == pytest.approx(4, abs=0.7)  # przeglądarka zaokrągla położenie kół
            assert angle == pytest.approx(math.degrees(math.atan2(by - ay, bx - ax)), abs=1)
    assert total == len(found["feet"])


def test_point_label_and_keyboard_open_the_card(open_map):
    page = open_map("slytherin")
    _point(page, "goathland").locator(".label").click()
    _wait_place(page, "goathland")
    assert _point(page, "goathland").get_attribute("aria-label") == "Goathland, village station"
    _point(page, "durham").focus()
    page.keyboard.press("Shift")  # fokus z klawiatury, więc obrys jest widoczny
    style = "e => [getComputedStyle(e).outlineWidth, getComputedStyle(e).outlineColor]"
    assert _point(page, "durham").evaluate(style) == ["2px", "rgb(31, 122, 85)"]
    for key, place_id in (("Enter", "durham"), ("Space", "alnwick")):
        _point(page, place_id).focus()
        page.keyboard.press(key)
        _wait_place(page, place_id)
        assert page.evaluate(FOCUSED) == f"{BY_ID[place_id]['name']}, {BY_ID[place_id]['role']}"


def test_nothing_is_loaded_from_the_internet(open_map, app_url):
    page = open_map()
    urls = []
    page.on("request", lambda request: urls.append(request.url))
    for place_id in ROUTE[1:]:
        _point(page, place_id).click()
        _wait_place(page, place_id)
    assert any(url.endswith("/static/places/glenfinnan.jpg") for url in urls)
    assert [url for url in urls if not url.startswith((app_url, app_url.replace("http", "ws"), "data:", "blob:"))] == []
    links = page.locator(".st-key-ma_panel figcaption a")
    place = BY_ID[ROUTE[-1]]
    assert [link.get_attribute("href") for link in links.all()] == [place["photo_url"], place["photo_license_url"]]
    assert {link.get_attribute("target") for link in links.all()} == {"_blank"}
    links.first.focus()
    page.keyboard.press("Shift")  # fokus z klawiatury, więc obrys jest widoczny
    assert links.first.evaluate("e => getComputedStyle(e).outlineColor") == "rgb(246, 239, 221)"


def test_place_survives_other_page_in_browser(open_map):
    page = open_map()
    _point(page, "durham").click()
    _wait_place(page, "durham")
    page.locator(SEL_MENU).get_by_role("link", name="Sorting Hat").click()
    page.wait_for_url("**/sorting-hat*")
    page.get_by_role("button", name="Begin").wait_for()
    wait_ready(page)
    page.locator(SEL_MENU).get_by_role("link", name="Map of Places").click()
    page.wait_for_url("**/map*")
    _wait_place(page, "durham")


def test_place_from_home_page(open_map):
    page = open_map("hufflepuff", name="home")
    page.locator('.st-key-ho_map .row[data-id="lacock"]').click()
    page.wait_for_url("**/map?house=hufflepuff")
    _wait_place(page, "lacock")


@pytest.mark.parametrize("size", SIZES)
def test_film_filter_and_long_route(open_map, films_url, size):
    page = open_map(size=size, url=films_url)
    assert page.locator(".st-key-ma_films button").all_inner_texts() == ["All", "1", "2", "3", "7.1", "7.2"]
    feet = page.locator(".st-key-ma_map .feet g").count()
    page.get_by_role("button", name="7.1", exact=True).press("Enter")
    page.locator('.st-key-ma_map [data-id="london"].dim').wait_for()
    wait_ready(page)
    dimmed = page.locator(".st-key-ma_map .point.dim")
    points = page.locator(".st-key-ma_map .point").count()
    assert dimmed.count() == points - 1 and _point(page, "malham-cove").get_attribute("class") == "point left on"
    assert dimmed.first.locator(".dot").evaluate("e => getComputedStyle(e).opacity") == "0.3"
    assert page.locator(".st-key-ma_map .feet g").count() == feet
    pills = page.locator(".st-key-ma_films").bounding_box()
    assert pills["x"] == 40 and pills["y"] + pills["height"] == pytest.approx(size[1] - 24, abs=1)
    _point(page, "glenfinnan").click()
    _wait_place(page, "glenfinnan")
    assert page.evaluate(FITS, SEL_SCROLLER)


@pytest.mark.parametrize("width", (390, 700, 899, 900, 1100, 1279))
def test_narrow_windows(open_map, width):
    page = open_map(size=(width, 900))
    assert scroll_width(page) <= width
    sea, side = (page.locator(f".st-key-ma_{name}").bounding_box() for name in ("sea", "panel"))
    if width < 900:
        assert side["y"] >= sea["y"] + sea["height"]
    else:
        assert side["x"] == sea["width"] == width - 420
    title, land = (page.locator(s).bounding_box() for s in (".km-page-header", ".st-key-ma_map .land-box"))
    assert title["y"] + title["height"] <= land["y"] + 1
    found = _geometry(page)
    assert all(found["map"][0] <= box[0] and box[2] <= found["map"][2] for box in found["labels"].values())


def test_theme_colors(open_map):
    for house in HOUSES.values():
        page = open_map(house.key)
        rgb = "rgb({}, {}, {})".format(*(int(house.dd[i : i + 2], 16) for i in (1, 3, 5)))
        assert page.locator(".st-key-ma_map .on .dot").first.evaluate("e => getComputedStyle(e).backgroundColor") == rgb
        assert rgb in page.locator(".st-key-ma_panel").evaluate("e => getComputedStyle(e).backgroundImage")
        page.context.close()

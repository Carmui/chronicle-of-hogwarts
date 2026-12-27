"""Spells & Potions: dane, księga, stany strony i interakcje w przeglądarce."""

import json
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from km.components.potion_shelf import SHAPES, bottle_svg, shelf_html
from km.components.spellbook import SOURCE_URL, chart_html, potion_html, spell_html
from km.data import CATEGORIES, spells_in
from km.theme import HOUSES, SEL_MENU, SEL_SCROLLER
from km.ui import sort_key_pl
from tools.screenshot import open_page, scroll_width, serve, wait_ready

ROOT = Path(__file__).resolve().parents[1]


def _items(name):
    return json.loads((ROOT / f"data/{name}.json").read_text(encoding="utf-8"))["items"]


SPELLS = sorted(_items("spells"), key=lambda spell: sort_key_pl(spell["name"]))
POTIONS = _items("potions")
PEOPLE = {person["id"]: person for person in _items("characters")}
VOLUMES = {volume["id"]: volume["short_title"] for volume in _items("volumes")}
IDS = [spell["id"] for spell in SPELLS]
BY_ID = {spell["id"]: spell for spell in SPELLS}
META = {"is_sample": False}


def _in(category=None, volume=None):
    """Id zaklęć, które powinny zostać po filtrach."""
    return [
        s["id"] for s in SPELLS
        if category in (None, s["category"]) and (volume is None or (s["uses_by_volume"] and s["uses_by_volume"][volume - 1]))
    ]  # fmt: skip


# --- Dane ---------------------------------------------------------------------


def test_required_spells_and_all_fields_filled():
    required = {
        "accio", "alohomora", "expecto-patronum", "expelliarmus", "lumos", "obliviate", "protego", "wingardium-leviosa",
    }  # fmt: skip
    assert len(SPELLS) >= 20 and required <= set(IDS)
    assert {spell["category"] for spell in SPELLS} == set(CATEGORIES)
    assert all(spell["description"] and spell["wand_path"] for spell in SPELLS)
    assert BY_ID["finite-incantatem"]["uses_by_volume"] == []  # źródło nie podaje liczb
    assert all(any(spell["uses_by_volume"]) for spell in SPELLS if spell["uses_by_volume"])


def test_spells_in_a_volume():
    spells = [{"uses_by_volume": uses} for uses in ([], [0] * 7, [0, 2, 0, 0, 0, 0, 0])]
    assert spells_in(spells, None) == spells and spells_in(spells, 2) == spells[2:] and spells_in(spells, 1) == []


def test_casters_appear_in_a_volume_with_the_spell():
    for spell in (s for s in SPELLS if s["uses_by_volume"]):
        volumes = {number for number, uses in enumerate(spell["uses_by_volume"], start=1) if uses}
        assert [p for p in spell["cast_by"] if not volumes & set(PEOPLE[p]["volumes"])] == [], spell["id"]


def test_wand_paths_stay_in_the_field():
    for spell in SPELLS:
        numbers = [float(number) for number in re.findall(r"-?\d+(?:\.\d+)?", spell["wand_path"])]
        assert all(10 <= x <= 370 for x in numbers[::2]) and all(5 <= y <= 145 for y in numbers[1::2]), spell["id"]
    assert len({spell["wand_path"] for spell in SPELLS}) == len(SPELLS)


def test_potions_are_complete():
    shapes = {
        "polyjuice-potion": "cone", "felix-felicis": "round", "amortentia": "square",
        "veritaserum": "round", "wolfsbane-potion": "cone", "draught-of-living-death": "square",
    }  # fmt: skip
    assert shapes.items() <= {potion["id"]: potion["bottle"] for potion in POTIONS}.items()
    assert all(p["effect"] and p["appearance"] and p["color"] and p["volumes"] for p in POTIONS)


# --- Księga i szafka ----------------------------------------------------------


def test_chart_is_proportional_and_survives_zeros():
    html = chart_html([0, 0, 9, 3, 0, 0, 0], "Sample data")
    assert re.findall(r"--share:([\d.]+)", html) == ["0.000", "0.000", "1.000", "0.333", "0.000", "0.000", "0.000"]
    assert html.count('class="stem"') == 2 and html.count('class="dot"') == 5
    assert "book 3: 9, book 4: 3" in html and "Sample data" in html
    empty = chart_html([0] * 7, "")
    assert empty.count('class="dot"') == 7 and "stem" not in empty and "km-sample" not in empty


def test_spell_pages_turn_cyclically_and_escape_text():
    three = [{**SPELLS[0], "id": f"z{i}", "name": f"<b>{i}"} for i in range(3)]
    html = spell_html(three[0], META, PEOPLE, three)
    assert 'data-turn="z2"' in html and 'data-turn="z1"' in html and "1 of 3" in html and "<b>" not in html
    assert 'aria-label="Previous spell: &lt;b&gt;2"' in html and 'aria-label="Next spell: &lt;b&gt;1"' in html
    assert "data-turn" not in spell_html(three[0], META, PEOPLE, three[:1])  # jedno na liście
    assert "data-turn" not in spell_html(three[0], META, PEOPLE, [])  # pusta lista


def test_missing_values_have_a_text():
    html = spell_html({**SPELLS[0], "uses_by_volume": [], "cast_by": []}, META, PEOPLE, SPELLS)
    assert html.count("No data") == 2 and 'class="chart"' not in html and SOURCE_URL not in html
    assert potion_html({**POTIONS[0], "ingredients": []}).count("No data") == 1


def test_chart_caption_names_the_source():
    spell = BY_ID["accio"]
    html = spell_html(spell, META, PEOPLE, SPELLS)
    assert SOURCE_URL in html and "Skyler Johnson" in html and "Sample data" not in html
    sample = spell_html(spell, {"is_sample": True}, PEOPLE, SPELLS)
    assert "Sample data" in sample and SOURCE_URL not in sample
    other, both = ({**spell, "source": source} for source in ("https://example.org/", f"https://example.org/ ; {SOURCE_URL}"))
    assert "Skyler Johnson" not in spell_html(other, META, PEOPLE, SPELLS) and SOURCE_URL in spell_html(both, META, PEOPLE, SPELLS)


def test_shelves_follow_the_number_of_potions():
    assert [shelf_html((POTIONS * 2)[:n]).count('class="shelf"') for n in (0, 1, 2, 5, 6, 7)] == [0, 1, 1, 3, 3, 4]
    assert len({bottle_svg({**POTIONS[0], "bottle": shape}) for shape in SHAPES}) == 3
    assert bottle_svg(POTIONS[0]) in potion_html(POTIONS[0])  # ten sam rysunek


# --- AppTest ------------------------------------------------------------------


@pytest.fixture
def spells_app():
    def start(**state):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
        for key, value in state.items():
            at.session_state[key] = value
        at.switch_page("views/spells.py").run()
        assert not at.exception and not at.error
        return at

    return start


def _component(at, name):
    found = [c.proto for c in at.get("bidi_component") if c.proto.component_name == name]
    return json.loads(found[0].json) if found else None


def _state(at):
    """(id w spisie, zaznaczone, otwarte); sprawdza zgodność spisu, księgi, szafki i `spell_id`."""
    rows = _component(at, "km_pick_list")
    book = _component(at, "km_spellbook")["html"]
    potion = _component(at, "km_potion_shelf")["selected"]
    opened = at.session_state["spell_id"]
    record = next(p for p in POTIONS if p["id"] == potion) if potion else BY_ID[opened]
    assert f"<h2>{record['name']}</h2>" in book
    assert opened == (f"potion:{potion}" if potion else record["id"])
    if rows:
        assert rows["selected"] == (None if potion else opened)
    return [row["id"] for row in rows["rows"]] if rows else [], opened


def test_default_view(spells_app):
    at = spells_app()
    assert _state(at) == (IDS, "expecto-patronum")
    keys = [button.key for button in at.button if button.key.startswith("km_pill_sp_")]
    assert keys == [f"km_pill_sp_category_{name}" for name in ("all", *CATEGORIES)]
    assert "sp_close_volume" not in {button.key for button in at.button}
    assert _component(at, "km_potion_shelf")["dimmed"] == []


@pytest.mark.parametrize("category", CATEGORIES)
def test_category_filter_opens_first_match(spells_app, category):
    at = spells_app()
    at.button(key=f"km_pill_sp_category_{category}").click().run()
    expected = _in(category)
    opened = "expecto-patronum" if "expecto-patronum" in expected else expected[0]
    assert _state(at) == (expected, opened)


@pytest.mark.parametrize("volume", range(1, 8))
def test_volume_filter(spells_app, volume):
    at = spells_app(volume=volume)
    expected = _in(volume=volume)
    assert expected and _state(at)[0] == expected
    assert "Spells from the chosen book" in "".join(element.proto.body for element in at.html)
    outside = [p["id"] for p in POTIONS if volume not in p["volumes"]]
    assert _component(at, "km_potion_shelf")["dimmed"] == outside
    button = at.button(key="sp_close_volume")
    assert button.label == f"Close {VOLUMES[volume]}"
    button.click().run()
    assert at.session_state["volume"] is None and _state(at)[0] == IDS


def test_empty_list_keeps_the_last_spell(spells_app):
    at = spells_app(volume=1)
    opened = _state(at)[1]
    at.button(key="km_pill_sp_category_unforgivable").click().run()
    assert _state(at) == ([], opened)
    assert "data-turn" not in _component(at, "km_spellbook")["html"]
    assert any("No spell matches the filters" in element.proto.body for element in at.html)
    at.button(key="km_reset_sp_none").click().run()
    assert at.session_state["volume"] is None and _state(at) == (IDS, opened)


@pytest.mark.parametrize("potion", POTIONS, ids=lambda potion: potion["id"])
def test_potion_from_search_stays_open_under_filters(spells_app, potion):
    at = spells_app(spell_id=f"potion:{potion['id']}", volume=3)
    assert _state(at) == (_in(volume=3), f"potion:{potion['id']}")
    at.button(key="km_pill_sp_category_unforgivable").click().run()
    assert _state(at) == ([], f"potion:{potion['id']}")
    assert len(re.findall("<button", _component(at, "km_potion_shelf")["html"])) == len(POTIONS)


@pytest.mark.parametrize("spell_id", ("nie-ma", "potion:nie-ma"))
def test_unknown_id_opens_first_spell(spells_app, spell_id):
    assert _state(spells_app(spell_id=spell_id)) == (IDS, IDS[0])


def test_returning_keeps_state_but_search_result_wins_over_category(spells_app):
    at = spells_app()
    at.button(key="km_pill_sp_category_unforgivable").click().run()
    before = _state(at)
    at.switch_page("views/map.py").run()
    at.switch_page("views/spells.py").run()
    assert _state(at) == before
    at.switch_page("views/home.py").run()
    at.session_state["spell_id"] = "lumos"  # tak robi wyszukiwarka
    at.switch_page("views/spells.py").run()
    assert _state(at) == (IDS, "lumos")


def test_category_without_spells_has_no_pill(spells_app, data_dir):
    path = data_dir / "spells.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["items"] = [item for item in raw["items"] if item["category"] != "transfiguration"]
    path.write_text(json.dumps(raw), encoding="utf-8")
    keys = {button.key for button in spells_app().button}
    assert "km_pill_sp_category_transfiguration" not in keys and "km_pill_sp_category_utility" in keys


# --- Przeglądarka -------------------------------------------------------------


@pytest.fixture
def open_spells(browser, app_url):
    """Otwiera stronę w osobnej sesji. Błędy konsoli przerywają test na końcu."""
    contexts, messages = [], []

    def opener(house="gryffindor", size=(1280, 880), url=app_url, volume=None, **options):
        context = browser.new_context(viewport={"width": size[0], "height": size[1]}, **options)
        contexts.append(context)
        page = context.new_page()
        page.on("console", lambda m: messages.append(m.text)
                if m.type in ("error", "warning") and "/_stcore/" not in m.location["url"] else None)  # fmt: skip
        page.on("pageerror", lambda error: messages.append(str(error)))
        if volume:
            open_page(page, url, "home", house)
            page.locator(".st-key-ho_books button").nth(volume - 1).click()
            page.locator(".st-key-ho_shelf_top").get_by_text(VOLUMES[volume]).wait_for()
            wait_ready(page)
            page.locator(SEL_MENU).get_by_role("link", name="Spells & Potions").click()
            page.wait_for_url("**/spells*")
        else:
            open_page(page, url, "spells", house)
        page.locator(".st-key-sp_book h2").wait_for()
        page.locator(".st-key-sp_shelf button").first.wait_for()
        wait_ready(page)
        return page

    yield opener
    for context in contexts:
        context.close()
    assert messages == []


def _row(page, spell_id):
    return page.locator(f'.st-key-sp_list button[data-id="{spell_id}"]')


def _potion(page, potion_id):
    return page.locator(f'.st-key-sp_shelf button[data-id="{potion_id}"]')


def _wait_spell(page, spell_id):
    """Spis i księga pokazują to samo zaklęcie, a żaden eliksir nie jest otwarty."""
    page.locator(".st-key-sp_book h2").get_by_text(BY_ID[spell_id]["name"], exact=True).wait_for()
    page.locator(f'.st-key-sp_list button[data-id="{spell_id}"][aria-current="true"]').wait_for()
    wait_ready(page)
    assert page.locator('.st-key-sp_list [aria-current="true"]').count() == 1
    assert page.locator('.st-key-sp_shelf [aria-pressed="true"]').count() == 0


def _wait_potion(page, potion):
    page.locator(".st-key-sp_book h2").get_by_text(potion["name"], exact=True).wait_for()
    page.locator(f'.st-key-sp_shelf button[data-id="{potion["id"]}"][aria-pressed="true"]').wait_for()
    wait_ready(page)
    assert page.locator('.st-key-sp_shelf [aria-pressed="true"]').count() == 1
    assert page.locator('.st-key-sp_list [aria-current="true"]').count() == 0


FOCUSED = """() => { let e = document.activeElement;
  while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement; return e?.ariaLabel ?? e?.textContent; }"""

FITS = "s => { const e = document.querySelector(s); return e.scrollHeight <= e.clientHeight; }"

# Elementy, które wychodzą poza swoją kartkę albo na siebie nachodzą.
OUTSIDE = """(page) => {
  const box = page.getBoundingClientRect();
  const parts = [...page.children].map((e) => [e, e.getBoundingClientRect()]);
  return parts.filter(([e, r], i) => r.bottom > box.bottom + .5 || r.right > box.right + .5 || r.height < 10
    || [...e.querySelectorAll('*')].some((n) => n.getBoundingClientRect().right > box.right + .5) || (i && r.top < parts[i - 1][1].bottom - .5))
    .map(([e]) => e.className?.baseVal ?? (e.className || e.tagName));
}"""


def _assert_book_fits(page):
    pages = page.locator(".st-key-sp_book .page")
    assert pages.count() == 2
    assert [part.evaluate(OUTSIDE) for part in pages.all()] == [[], []]


def test_turning_pages_with_mouse_and_keyboard(open_spells):
    page = open_spells()
    index = IDS.index("expecto-patronum")
    page.get_by_role("button", name=f"Next spell: {SPELLS[index + 1]['name']}").click()
    _wait_spell(page, IDS[index + 1])
    for step in (2, 3):  # fokus zostaje na strzałce
        assert page.evaluate(FOCUSED).startswith("Next spell")
        page.keyboard.press("Enter")
        _wait_spell(page, IDS[index + step])
    page.locator('.st-key-sp_book [data-focus="previous"]').press("Space")
    _wait_spell(page, IDS[index + 2])
    assert page.locator(".st-key-sp_book .turn span").inner_text() == f"{index + 3} of {len(IDS)}"
    box, row = page.locator(".st-key-sp_list .list").bounding_box(), _row(page, IDS[index + 2]).bounding_box()
    assert box["y"] <= row["y"] and row["y"] + row["height"] <= box["y"] + box["height"]


def test_pages_turn_in_a_circle_within_the_filter(open_spells):
    page = open_spells()
    page.get_by_role("button", name="Unforgivable", exact=True).click()
    ids = _in("unforgivable")
    _wait_spell(page, ids[0])
    for spell_id in (*ids[1:], ids[0]):
        page.locator('.st-key-sp_book [data-focus="next"]').click()
        _wait_spell(page, spell_id)
    page.locator('.st-key-sp_book [data-focus="previous"]').click()
    _wait_spell(page, ids[-1])


def test_potion_pages_turn_in_shelf_order_under_filters(open_spells):
    page = open_spells(size=(1920, 911))
    page.get_by_role("button", name="Unforgivable", exact=True).click()
    _wait_spell(page, _in("unforgivable")[0])
    _potion(page, POTIONS[0]["id"]).click()
    _wait_potion(page, POTIONS[0])
    for number, potion in enumerate((*POTIONS[1:], POTIONS[0]), start=2):
        page.get_by_role("button", name=f"Next potion: {potion['name']}").click()
        _wait_potion(page, potion)
        position = (number - 1) % len(POTIONS) + 1
        assert page.locator(".st-key-sp_book .turn span").inner_text() == f"{position} of {len(POTIONS)}"
        assert page.evaluate(FOCUSED).startswith("Next potion")  # fokus zostaje na strzałce
    page.locator('.st-key-sp_book [data-focus="previous"]').press("Enter")
    _wait_potion(page, POTIONS[-1])
    # Naczynie sięga do stopki, a stopki obu stron stoją na tej samej wysokości.
    bottle = page.locator(".st-key-sp_book .left .bottle").bounding_box()
    left, right = (page.locator(f".st-key-sp_book .{side} .turn").bounding_box() for side in ("left", "right"))
    assert bottle["height"] > 250 and 0 <= left["y"] - bottle["y"] - bottle["height"] <= 12
    assert left["y"] + left["height"] == pytest.approx(right["y"] + right["height"], abs=1)


def test_list_and_potions_with_keyboard(open_spells):
    page = open_spells("slytherin")
    _row(page, "expecto-patronum").focus()
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    _wait_spell(page, IDS[IDS.index("expecto-patronum") + 1])
    potion = POTIONS[1]
    _potion(page, potion["id"]).focus()
    page.keyboard.press("Shift")  # fokus z klawiatury, więc obrys jest widoczny
    style = "e => [getComputedStyle(e).outlineWidth, getComputedStyle(e).outlineColor]"
    assert _potion(page, potion["id"]).evaluate(style) == ["2px", "rgb(31, 122, 85)"]
    page.keyboard.press("Enter")
    _wait_potion(page, potion)
    assert page.evaluate(FOCUSED) == potion["name"]
    _row(page, "accio").click()
    _wait_spell(page, "accio")


def test_focus_is_visible_on_the_dark_cabinet(open_spells):
    page = open_spells(size=(1600, 900))
    _potion(page, POTIONS[0]["id"]).focus()
    page.keyboard.press("Shift")
    style = "e => [getComputedStyle(e).outlineWidth, getComputedStyle(e).outlineColor]"
    assert _potion(page, POTIONS[0]["id"]).evaluate(style) == ["2px", "rgb(246, 239, 221)"]


def test_hover_lifts_the_bottle_and_open_one_stays_up(open_spells):
    page = open_spells()
    shift = "e => new DOMMatrix(getComputedStyle(e).transform).f"
    first, second = (_potion(page, potion["id"]) for potion in POTIONS[:2])
    second.hover()
    page.wait_for_timeout(250)
    assert (first.locator("svg").evaluate(shift), second.locator("svg").evaluate(shift)) == (0, -4)
    first.click()
    _wait_potion(page, POTIONS[0])
    page.mouse.move(5, 500)
    page.wait_for_timeout(250)
    assert (first.locator("svg").evaluate(shift), second.locator("svg").evaluate(shift)) == (-4, 0)


@pytest.mark.parametrize("key", (None, "Enter"))
def test_caster_opens_the_character_card(open_spells, key):
    page = open_spells("ravenclaw")
    person = page.locator('.st-key-sp_book [data-person="luna-lovegood"]')
    person.press(key) if key else person.click()
    page.wait_for_url("**/characters?house=ravenclaw")
    page.locator(".st-key-ch_card h2").get_by_text("Luna Lovegood", exact=True).wait_for()
    wait_ready(page)
    page.locator(SEL_MENU).get_by_role("link", name="Spells & Potions").click()
    _wait_spell(page, "expecto-patronum")


@pytest.mark.parametrize("size", ((1280, 880), (1600, 900), (1920, 911)))
def test_volume_book_and_empty_list(open_spells, size):
    page = open_spells(size=size, volume=3)
    badge = page.locator(".st-key-sp_volume")
    assert badge.locator(".book").inner_text().split() == ["Book", "3", "Prisoner", "of", "Azkaban"]
    box = badge.bounding_box()
    title = page.locator(".km-page-header h1").evaluate(
        "e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect().right; }"
    )
    pills = page.locator('[class*="st-key-km_pill_sp_"]').first.bounding_box()
    assert title < box["x"] and box["x"] + box["width"] + 9 <= pills["x"]  # krzyżyk wystaje o 9 px
    top = page.locator(".st-key-sp_side").bounding_box()["y"]
    assert box["y"] + box["height"] <= top
    assert page.evaluate(FITS, SEL_SCROLLER)
    page.get_by_role("button", name="Unforgivable", exact=True).click()
    page.get_by_text("No spell matches the filters").wait_for()
    assert page.evaluate(FITS, SEL_SCROLLER)
    page.get_by_role("button", name="All", exact=True).click()
    page.locator(".st-key-sp_list button").first.wait_for()
    badge.get_by_role("button", name="Close Prisoner of Azkaban").click()
    badge.wait_for(state="detached")
    page.locator(".st-key-sp_list button").nth(len(IDS) - 1).wait_for()
    assert page.locator(".st-key-sp_side").bounding_box()["y"] == top  # układ nie skacze


@pytest.mark.parametrize("size", ((1280, 880), (1535, 880), (1536, 880), (1600, 900), (1920, 911)))
def test_everything_fits_without_vertical_scrolling(open_spells, size):
    page = open_spells(size=size)
    assert page.evaluate(FITS, SEL_SCROLLER) and scroll_width(page) <= size[0]
    shelf, book, listing = (page.locator(f".st-key-sp_{s}").bounding_box() for s in ("shelf .case", "book .book", "list .list"))
    assert listing["y"] + listing["height"] == pytest.approx(shelf["y"] + shelf["height"], abs=1)
    assert shelf["y"] + shelf["height"] == pytest.approx(size[1] - 24, abs=1)
    if size[0] >= 1536:
        assert (shelf["width"], shelf["y"], shelf["height"]) == (340, book["y"], book["height"])
    else:
        assert shelf["height"] == 148 and shelf["y"] > book["y"] + book["height"]
    # Najdłuższa nazwa ma dwa wiersze, ale mieści się na listwie (40 px).
    clipped = "all => all.filter((e) => e.scrollWidth > e.clientWidth || e.offsetHeight > 37).map((e) => e.textContent)"
    assert page.locator(".st-key-sp_shelf .label").evaluate_all(clipped) == []
    # Każde zaklęcie i każdy eliksir w tej samej księdze: nic nie wychodzi poza kartki.
    pages = {s["id"]: spell_html(s, META, PEOPLE, SPELLS) for s in SPELLS} | {p["id"]: potion_html(p, POTIONS) for p in POTIONS}
    bad = page.locator(".st-key-sp_book .book").evaluate(
        f"""(book, all) => {{ const check = {OUTSIDE}; const saved = book.innerHTML; const bad = {{}};
             for (const [id, html] of Object.entries(all)) {{
               book.innerHTML = html;
               const found = [...book.children].flatMap(check);
               if (found.length) bad[id] = found;
             }}
             book.innerHTML = saved; return bad; }}""",
        pages,
    )
    assert bad == {}
    for potion in POTIONS:
        _potion(page, potion["id"]).click()
        _wait_potion(page, potion)
        assert page.evaluate(FITS, SEL_SCROLLER)
        _assert_book_fits(page)


def test_potions_outside_the_volume_are_dimmed_but_open(open_spells):
    page = open_spells(size=(1920, 911), volume=3)
    outside = {p["id"] for p in POTIONS if 3 not in p["volumes"]}
    assert outside and len(outside) < len(POTIONS)
    opacity = "e => getComputedStyle(e).opacity"
    for potion in POTIONS:
        button = _potion(page, potion["id"])
        dim = potion["id"] in outside
        assert button.locator(".bottle").evaluate(opacity) == ("0.3" if dim else "1"), potion["id"]
        assert button.locator(".label").evaluate(opacity) == "1"
        assert button.get_attribute("aria-description") == ("Does not appear in the chosen book" if dim else None)
    potion = next(p for p in POTIONS if p["id"] in outside)
    _potion(page, potion["id"]).click()
    _wait_potion(page, potion)
    assert _potion(page, potion["id"]).locator(".bottle").evaluate(opacity) == "1"


# Najszerszy wiersz tytułu nie wychodzi poza papier (od 158 do 307 z 316 jednostek rysunku).
PAPER = """(book) => { const box = book.getBoundingClientRect(), range = document.createRange();
  range.selectNodeContents(book.querySelector('.name')); const text = range.getBoundingClientRect();
  return [(text.left - box.left) / box.width * 316, (text.right - box.left) / box.width * 316]; }"""


@pytest.mark.parametrize("volume", VOLUMES)
def test_volume_titles_stay_on_the_page(open_spells, volume):
    page = open_spells(volume=volume)
    for width in (1280, 1535, 1536, 1920):
        page.set_viewport_size({"width": width, "height": 880})
        left, right = page.locator(".st-key-sp_volume .book").evaluate(PAPER)
        assert left >= 158 and right <= 307, width


def test_wand_and_chart_drawing(open_spells):
    page = open_spells(size=(1600, 900))
    for spell_id in ("avada-kedavra", "wingardium-leviosa"):
        _row(page, spell_id).click()
        _wait_spell(page, spell_id)
        numbers = [float(n) for n in re.findall(r"[\d.]+", BY_ID[spell_id]["wand_path"])]
        place = "e => { const m = e.transform.baseVal.consolidate().matrix; return [m.e, m.f]; }"
        field = page.locator(".st-key-sp_book .field")
        assert field.locator(".from").evaluate(place) == pytest.approx(numbers[:2], abs=0.1)
        assert field.locator(".to").evaluate(place) == pytest.approx(numbers[-2:], abs=0.1)
    uses = BY_ID["wingardium-leviosa"]["uses_by_volume"]
    stems = page.locator(".st-key-sp_book .stem").evaluate_all("all => all.map((e) => e.offsetHeight)")
    assert stems[1] / stems[0] == pytest.approx(uses[4] / uses[0], abs=0.02)


@pytest.mark.parametrize("size", ((1280, 880), (1366, 880), (1440, 880), (1535, 880), (1536, 880)))
def test_chart_shows_differences_with_many_casters(open_spells, size):
    """Expecto Patronum ma najwięcej rzucających, więc na wykres zostaje najmniej miejsca."""
    page = open_spells(size=size)
    stems = page.locator(".st-key-sp_book .stem").evaluate_all("all => all.map((e) => e.offsetHeight)")
    uses = [value for value in BY_ID["expecto-patronum"]["uses_by_volume"] if value]
    ranked = [height for _, height in sorted(zip(uses, stems, strict=True))]
    assert ranked == sorted(set(ranked)) and ranked[-1] >= 4 * ranked[0], stems


def test_potion_volumes_stay_in_one_row(open_spells):
    page = open_spells(size=(1536, 880))
    _potion(page, POTIONS[0]["id"]).click()
    _wait_potion(page, POTIONS[0])
    tops = page.locator('.st-key-sp_book [aria-label^="Book "]').evaluate_all("all => all.map((e) => e.offsetTop)")
    assert len(tops) == 7 and len(set(tops)) == 1


@pytest.mark.parametrize("size", ((1280, 880), (1920, 911)))
def test_start_label_does_not_cover_the_line(open_spells, size):
    page = open_spells(size=size)
    covered = """(field) => {
      const label = field.querySelector('.start').getBoundingClientRect();
      const trace = field.querySelector('.trace');
      const matrix = trace.getScreenCTM();
      const radius = 2 * matrix.a;
      for (let i = 0; i < trace.getTotalLength(); i += 2) {
        const p = trace.getPointAtLength(i).matrixTransform(matrix);
        if (p.x > label.left - radius && p.x < label.right + radius && p.y > label.top - radius && p.y < label.bottom + radius)
          return true;
      }
      return false; }"""
    found = []
    for spell_id in IDS:
        _row(page, spell_id).click()
        page.locator(".st-key-sp_book h2").get_by_text(BY_ID[spell_id]["name"], exact=True).wait_for()
        if page.locator(".st-key-sp_book .field").evaluate(covered):
            found.append(spell_id)
    assert found == []


@pytest.mark.parametrize("width", (390, 700, 900, 1100, 1279))
def test_narrow_windows(open_spells, width):
    page = open_spells(size=(width, 900))
    assert scroll_width(page) <= width
    side, book, shelf = (page.locator(f".st-key-sp_{name}").bounding_box() for name in ("side", "book", "shelf"))
    assert side["y"] + side["height"] <= book["y"] and book["y"] + book["height"] <= shelf["y"]
    _assert_book_fits(page)
    _potion(page, POTIONS[0]["id"]).click()
    _wait_potion(page, POTIONS[0])
    _assert_book_fits(page)
    left, right = (part.bounding_box() for part in page.locator(".st-key-sp_book .page").all())
    assert (right["y"] > left["y"]) == (width < 900)


def test_spell_with_only_zeros(open_spells, tmp_path):
    folder = tmp_path / "data"
    folder.mkdir()
    for source in (ROOT / "data").glob("*.json"):
        raw = json.loads(source.read_text(encoding="utf-8"))
        if source.name == "spells.json":
            for item in raw["items"]:
                if item["id"] == "expecto-patronum":
                    item.update(uses_by_volume=[0] * 7, cast_by=[])
        (folder / source.name).write_text(json.dumps(raw), encoding="utf-8")
    (folder / "geo").mkdir()
    (folder / "geo/uk_ie.json").write_bytes((ROOT / "data/geo/uk_ie.json").read_bytes())
    with serve(env={"KM_DATA_DIR": str(folder)}) as url:
        page = open_spells(url=url)
        chart = page.locator(".st-key-sp_book .chart")
        assert (chart.locator(".dot").count(), chart.locator(".stem").count()) == (7, 0)
        assert chart.locator(".value").all_inner_texts() == ["0"] * 7
        assert chart.bounding_box()["height"] > 100
        assert page.locator(".st-key-sp_book .right").get_by_text("No data").is_visible()
        _assert_book_fits(page)
        page.context.close()


def test_theme_colors_and_reduced_motion(open_spells):
    for house in HOUSES.values():
        page = open_spells(house.key, reduced_motion="reduce")
        channels = ", ".join(str(int(house.d[i : i + 2], 16)) for i in (1, 3, 5))
        cover = page.locator(".st-key-sp_book .book").evaluate("e => getComputedStyle(e).backgroundColor")
        assert cover == f"rgb({channels})"
        bottle = page.locator(".st-key-sp_shelf .bottle").first
        assert bottle.evaluate("e => getComputedStyle(e).transitionProperty") == "none"
        page.context.close()

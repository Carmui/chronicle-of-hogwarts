"""Aplikacja jako całość: strony, nagłówek, motywy i stan wspólny."""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from km.theme import (
    COMMON,
    HOUSES,
    SEL_ALERT,
    SEL_APP,
    SEL_FOOTER,
    SEL_HEADER,
    SEL_LINK,
    SEL_LOGO,
    SEL_MENU,
    SEL_NAV_ACTIVE,
    SEL_PAGE,
    SEL_SKIP,
    SEL_THEME,
    SKIP_LABEL,
)
from tools.screenshot import open_page, screenshot_full, scroll_width, serve, wait_ready

ROOT = Path(__file__).resolve().parents[1]
VIEWS = {
    "home": ("views/home.py", "Strona główna"),
    "postacie": ("views/characters.py", "Postacie"),
    "zaklecia": ("views/spells.py", "Zaklęcia i eliksiry"),
    "mapa": ("views/map.py", "Mapa miejsc"),
    "tiara": ("views/quiz.py", "Tiara Przydziału"),
}


def _app():
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=15)


# --- AppTest ----------------------------------------------------------------


@pytest.mark.parametrize("name", VIEWS)
def test_page_runs_without_exceptions(name):
    at = _app().run()
    at.switch_page(VIEWS[name][0]).run()
    assert not at.exception
    assert not at.error
    assert any("<h1>" in element.proto.body for element in at.html)


def test_default_state():
    at = _app().run()
    state = at.session_state
    assert state["house"] == "gryffindor"
    assert state["character_id"] == "hermione-granger"
    assert state["spell_id"] == "expecto-patronum"
    assert state["quiz"] == {"answers": {}, "step": 0, "done": False}
    for key in ("volume", "character_house_filter", "place_id"):
        assert state[key] is None
    places = json.loads((ROOT / "data/places.json").read_text(encoding="utf-8"))["items"]
    order = {place["id"]: place["route_order"] for place in places if place["route_order"] is not None}
    assert state["route"] == sorted(order, key=order.get)


@pytest.mark.parametrize(("value", "house"), [("ravenclaw", "ravenclaw"), ("xyz", "gryffindor"), ("", "gryffindor")])
def test_house_from_address(value, house):
    at = _app()
    at.query_params["dom"] = value
    at.run()
    assert at.session_state["house"] == house
    assert not at.exception and not at.error


def test_house_button_sets_session_and_address():
    at = _app().run()
    at.button(key="km_house_slytherin").click().run()
    assert at.session_state["house"] == "slytherin"
    assert at.query_params["dom"] == "slytherin"
    at.switch_page("views/quiz.py").run()
    assert at.session_state["house"] == "slytherin"


def test_set_house_ignores_unknown_key():
    def script():
        import streamlit as st

        from km.theme import get_house, set_house

        set_house("slytherin")
        set_house("durmstrang")
        st.text(get_house().key)

    at = AppTest.from_function(script).run()
    assert at.text[0].value == "slytherin"


def test_footer_is_drawn_after_st_stop(monkeypatch):
    def stop(*args):
        import streamlit as st

        st.stop()

    monkeypatch.setattr("km.ui.page_header", stop)
    at = _app().run()
    assert not at.exception
    assert not any("<h1>" in element.proto.body for element in at.html)
    assert any("Nieoficjalny projekt fanowski" in element.proto.body for element in at.html)
    assert len(at.get("bidi_component")) == 1  # sync_aria()


def test_data_error_leaves_header_working(data_dir):
    (data_dir / "places.json").write_text("{", encoding="utf-8")
    at = _app().run()
    assert not at.exception
    assert at.error[0].value.startswith("data/places.json: niepoprawny JSON")
    at.button(key="km_house_ravenclaw").click().run()
    assert at.session_state["house"] == "ravenclaw"
    at.switch_page("views/characters.py").run()
    assert not at.error


# --- Przeglądarka -----------------------------------------------------------


@pytest.fixture
def open_app(browser, app_url):
    """Otwiera stronę w osobnym kontekście, czyli w osobnej sesji."""
    contexts = []

    def opener(name="home", house=None, width=1280, **options):
        context = browser.new_context(viewport={"width": width, "height": 1000}, **options)
        contexts.append(context)
        page = context.new_page()
        open_page(page, app_url, name, house)
        return page

    yield opener
    for context in contexts:
        context.close()


def _rgb(color):
    return "rgb({}, {}, {})".format(*(int(color[i : i + 2], 16) for i in (1, 3, 5)))


def _expect_house(page, key):
    """Czeka, aż nagłówek, H1 i przełącznik pokażą motyw domu."""
    house = HOUSES[key]
    page.wait_for_function(
        """([header, content, dark, main, label]) => {
          // Przy zmianie strony H1 przez chwilę nie istnieje.
          const color = (selector, name) => {
            const element = document.querySelector(selector);
            return element && getComputedStyle(element)[name];
          };
          const pressed = [...document.querySelectorAll('button[aria-pressed="true"]')].map((b) => b.ariaLabel);
          return color(header, 'backgroundColor') === dark && color(`${content} h1`, 'color') === main
            && pressed.includes(label);
        }""",
        arg=[SEL_HEADER, SEL_PAGE, _rgb(house.dd), _rgb(house.t), f"Motyw: {house.name}"],
        timeout=10_000,
    )


@pytest.mark.parametrize("name", VIEWS)
def test_direct_address(open_app, name):
    page = open_app(name)
    title = VIEWS[name][1]
    assert page.title() == f"{title} · Chronicle of Hogwarts"
    assert page.locator(f"{SEL_NAV_ACTIVE} a").inner_text() == title
    assert page.locator(f"{SEL_MENU} a[aria-current=page]").count() == 1
    assert page.locator(f"{SEL_PAGE} h1").count() == 1
    assert "Nieoficjalny projekt fanowski" in page.locator(SEL_FOOTER).inner_text()


def test_menu_opens_every_page_and_keeps_house(open_app):
    page = open_app()
    page.evaluate("window.kmSamePage = true")
    page.get_by_role("button", name="Motyw: Hufflepuff").click()
    _expect_house(page, "hufflepuff")
    for name, (_, title) in [*list(VIEWS.items())[1:], ("home", VIEWS["home"])]:
        page.locator(SEL_MENU).get_by_role("link", name=title, exact=True).click()
        page.wait_for_function("title => document.title.startsWith(title)", arg=f"{title} ·")
        page.locator(SEL_NAV_ACTIVE).get_by_text(title, exact=True).wait_for()
        _expect_house(page, "hufflepuff")
        path = "" if name == "home" else name
        assert re.search(rf"/{path}\?dom=hufflepuff$", page.url)
    assert page.evaluate("window.kmSamePage") is True  # bez przeładowania strony


def test_address_follows_the_house_after_going_back(open_app):
    page = open_app("mapa")
    for key in ("slytherin", "ravenclaw"):
        page.get_by_role("button", name=f"Motyw: {HOUSES[key].name}").click()
        _expect_house(page, key)
        page.wait_for_url(f"**/mapa?dom={key}")
    entries = page.evaluate("history.length")
    for _ in range(2):  # do wpisów sprzed obu zmian motywu
        page.go_back()
        page.wait_for_url("**/mapa?dom=ravenclaw")
        wait_ready(page)
        _expect_house(page, "ravenclaw")
    assert page.evaluate("history.length") == entries  # „Dalej” nadal działa
    page.reload()
    _expect_house(page, "ravenclaw")


def test_address_follows_the_house_after_a_quick_menu_click(open_app):
    page = open_app("mapa", house="gryffindor")
    # Najgorszy moment: adres ma już nowy dom, a link w menu jeszcze poprzedni. Kliknięcie
    # dociera do serwera dopiero wtedy, gdy przebieg po zmianie domu jest skończony.
    page.evaluate(
        """([menu, title]) => {
          const { send } = WebSocket.prototype;
          const { pushState } = history;
          history.pushState = function (...args) {
            pushState.apply(this, args);
            history.pushState = pushState;
            WebSocket.prototype.send = function (message) {
              window.kmRelease = () => { WebSocket.prototype.send = send; send.call(this, message); };
            };
            const link = [...document.querySelectorAll(`${menu} a`)].find((e) => e.textContent.trim() === title);
            queueMicrotask(() => link.click());
          };
        }""",
        [SEL_MENU, "Postacie"],
    )
    page.get_by_role("button", name="Motyw: Slytherin").click()
    page.wait_for_function("Boolean(window.kmRelease)")
    page.locator(f'{SEL_THEME} button[aria-label="Motyw: Slytherin"][aria-pressed="true"]').wait_for()
    page.wait_for_timeout(500)  # nagłówek i jego skrypt mają już nowy dom
    page.evaluate("window.kmRelease()")
    page.wait_for_timeout(500)  # adres sprzed kliknięcia menu też byłby poprawny
    page.wait_for_function("title => document.title.startsWith(title)", arg="Postacie ·")
    _expect_house(page, "slytherin")
    wait_ready(page)
    page.wait_for_url("**/postacie?dom=slytherin", timeout=5_000)
    page.reload()
    _expect_house(page, "slytherin")


# Liczy działające nasłuchy document i window oraz obserwatory aplikacji ze sync_aria().
_COUNT_LISTENERS = """
(() => {
  const active = new Map();
  const slot = (target, type, options) => {
    const name = target === document ? 'document' : target === window ? 'window' : null;
    const capture = typeof options === 'object' ? Boolean(options?.capture) : Boolean(options);
    const key = `${name} ${type} ${capture}`;
    if (name && !active.has(key)) active.set(key, new Set());
    return name && active.get(key);
  };
  const { addEventListener: add, removeEventListener: remove } = EventTarget.prototype;
  EventTarget.prototype.addEventListener = function (type, listener, options) {
    slot(this ?? window, type, options)?.add(listener);
    return add.call(this ?? window, type, listener, options);
  };
  EventTarget.prototype.removeEventListener = function (type, listener, options) {
    slot(this ?? window, type, options)?.delete(listener);
    return remove.call(this ?? window, type, listener, options);
  };
  const observers = new Set();
  const { observe, disconnect } = MutationObserver.prototype;
  MutationObserver.prototype.observe = function (target, options) {
    if (target.matches?.(APP) && options.attributeFilter?.includes('class')) observers.add(this);
    return observe.call(this, target, options);
  };
  MutationObserver.prototype.disconnect = function () {
    observers.delete(this);
    return disconnect.call(this);
  };
  window.kmActive = () => ({
    observers: observers.size,
    ...Object.fromEntries(['document focusin false', 'document focusout false', 'document click true',
      'window popstate false'].map((key) => [key, active.get(key)?.size ?? 0])),
  });
})();
"""


def test_header_script_keeps_one_set_of_listeners(open_app):
    page = open_app()
    page.add_init_script(_COUNT_LISTENERS.replace("APP", json.dumps(SEL_APP)))
    page.reload()
    _expect_house(page, "gryffindor")
    wait_ready(page)
    start = page.evaluate("kmActive()")
    assert start["observers"] == 1
    assert min(start.values()) >= 1
    for key, title in (("slytherin", "Postacie"), ("ravenclaw", "Mapa miejsc"), ("hufflepuff", "Strona główna")):
        page.get_by_role("button", name=f"Motyw: {HOUSES[key].name}").click()
        _expect_house(page, key)
        page.locator(SEL_MENU).get_by_role("link", name=title, exact=True).click()
        page.wait_for_function("title => document.title.startsWith(title)", arg=f"{title} ·")
        _expect_house(page, key)
        wait_ready(page)
        assert page.evaluate("kmActive()") == start


def test_logo_opens_home(open_app):
    page = open_app("mapa")
    page.locator(f"{SEL_LOGO} a").click()
    page.wait_for_function("document.title.startsWith('Strona główna')")


def test_two_sessions_have_independent_houses(open_app):
    first, second = open_app(), open_app()
    first.get_by_role("button", name="Motyw: Slytherin").click()
    _expect_house(first, "slytherin")
    second.get_by_role("button", name="Motyw: Ravenclaw").click()
    _expect_house(second, "ravenclaw")
    # Kolejny przebieg pierwszej sesji nie może przejąć motywu drugiej.
    first.locator(SEL_MENU).get_by_role("link", name="Postacie").click()
    first.wait_for_function("document.title.startsWith('Postacie')")
    _expect_house(first, "slytherin")
    _expect_house(second, "ravenclaw")


@pytest.mark.parametrize(("value", "house"), [("ravenclaw", "ravenclaw"), ("xyz", "gryffindor")])
def test_house_from_address_in_browser(open_app, value, house):
    page = open_app(house=value)
    _expect_house(page, house)
    assert page.locator(SEL_ALERT).count() == 0


@pytest.mark.parametrize("width", (1280, 1439, 1440, 1600))
def test_header_is_one_row_of_76_px(open_app, width):
    page = open_app(house="hufflepuff", width=width)
    header = page.locator(SEL_HEADER).bounding_box()
    assert header == {"x": 0, "y": 0, "width": width, "height": 76}

    items = page.locator(f"{SEL_HEADER} {SEL_LINK}, {SEL_HEADER} button").all()
    assert len(items) == 1 + len(VIEWS) + len(HOUSES)
    right = 0
    for item in items:
        box = item.bounding_box()
        assert box["x"] >= right, "elementy nachodzą na siebie"
        assert box["y"] >= 0 and box["y"] + box["height"] <= 76
        assert box["y"] + box["height"] / 2 == pytest.approx(38, abs=1)
        right = box["x"] + box["width"]
    assert right == pytest.approx(width - 40, abs=1)

    for text in page.locator(f"{SEL_HEADER} {SEL_LINK} p").all():
        lines = text.evaluate("e => { const r = document.createRange(); r.selectNodeContents(e);"
                              " return new Set([...r.getClientRects()].map((c) => Math.round(c.top))).size; }")  # fmt: skip
        assert lines == 1
    assert scroll_width(page) <= width


@pytest.mark.parametrize("width", (900, 960, 1059, 1120, 1132, 1159, 1160))
def test_narrow_header_fits_and_keeps_words_whole(open_app, width):
    page = open_app(width=width)
    assert page.locator(SEL_HEADER).bounding_box()["height"] == 76
    assert scroll_width(page) <= width
    last = page.locator(f"{SEL_THEME} button").last.bounding_box()
    assert last["x"] + last["width"] <= width
    right = 0
    for text in page.locator(f"{SEL_MENU} p").all():
        broken = text.evaluate("""e => {
          const node = document.createTreeWalker(e, NodeFilter.SHOW_TEXT).nextNode();
          return [...node.data.matchAll(/\\S+/g)].filter((word) => {
            const range = document.createRange();
            range.setStart(node, word.index);
            range.setEnd(node, word.index + word[0].length);
            return range.getClientRects().length > 1;
          }).map((word) => word[0]);
        }""")
        assert broken == []
        box = text.bounding_box()
        assert box["x"] >= right, "linki nachodzą na siebie"
        right = box["x"] + box["width"]


@pytest.mark.parametrize("width", (360, 390, 600, 779, 880, 899))
def test_header_has_two_rows_below_900(open_app, width):
    page = open_app("tiara", width=width)
    logo, menu, theme = (page.locator(s).bounding_box() for s in (SEL_LOGO, SEL_MENU, SEL_THEME))
    assert menu["y"] >= logo["y"] + logo["height"]
    assert menu["height"] <= 60
    assert theme["y"] + theme["height"] / 2 == pytest.approx(menu["y"] + menu["height"] / 2, abs=1)
    assert menu["x"] + menu["width"] <= theme["x"]
    assert page.locator(SEL_HEADER).bounding_box()["height"] <= 130
    assert scroll_width(page) <= width
    # Menu przewija się w swoim rzędzie, a bieżąca strona jest od razu w widoku.
    page.wait_for_function(
        """([menu, link]) => {
          const [box, item] = [menu, link].map((s) => document.querySelector(s).getBoundingClientRect());
          return item.right <= box.right + 1 && (item.left >= box.left - 1 || item.width > box.width);
        }""",
        arg=[SEL_MENU, f"{SEL_NAV_ACTIVE} a"],
    )
    first = page.locator(f"{SEL_MENU} a").first
    first.focus()
    assert first.bounding_box()["x"] >= menu["x"]


@pytest.mark.parametrize("width", (390, 1000, 1280, 1600))
def test_menu_focus_outline_is_fully_visible(open_app, width):
    page = open_app(house="slytherin", width=width)
    page.locator(f"{SEL_LOGO} a").focus()
    for index in range(len(VIEWS)):
        page.keyboard.press("Tab")
        link = page.locator(f"{SEL_MENU} a").nth(index)
        assert link.evaluate("e => e === document.activeElement")
        assert link.evaluate("e => getComputedStyle(e).outlineStyle") == "none"
        style = link.locator("p").evaluate(
            "e => { const s = getComputedStyle(e); return [s.outlineStyle, s.outlineWidth, s.outlineOffset, s.outlineColor]; }"
        )
        assert style == ["solid", "2px", "2px", "rgb(246, 239, 221)"]
        text, header = link.locator("p").bounding_box(), page.locator(SEL_HEADER).bounding_box()
        assert text["y"] - 4 >= header["y"]
        assert text["y"] + text["height"] + 4 <= header["y"] + header["height"]
        if width < 900:  # przewijane menu przycina to, co wystaje
            menu = page.locator(SEL_MENU).bounding_box()
            assert text["y"] - 4 >= menu["y"] and text["y"] + text["height"] + 4 <= menu["y"] + menu["height"]
            assert text["x"] - 4 >= menu["x"] - 0.5
            assert text["x"] + text["width"] + 4 <= menu["x"] + menu["width"] + 0.5 or text["width"] + 8 > menu["width"]


def test_house_switch_is_accessible(open_app):
    page = open_app(house="slytherin")
    buttons = page.locator(f"{SEL_THEME} button")
    assert [b.get_attribute("aria-label") for b in buttons.all()] == [f"Motyw: {h.name}" for h in HOUSES.values()]
    assert [b.get_attribute("aria-pressed") for b in buttons.all()] == ["false", "true", "false", "false"]
    box = buttons.first.bounding_box()
    assert (box["width"], box["height"]) == (38, 38)
    buttons.nth(1).focus()
    page.keyboard.press("Tab")
    assert buttons.nth(2).evaluate("e => getComputedStyle(e).outlineWidth") == "2px"
    for key, step, house in (("Enter", None, "ravenclaw"), ("Space", "Tab", "hufflepuff")):
        if step:
            page.keyboard.press(step)
        page.keyboard.press(key)
        _expect_house(page, house)
        # Streamlit tworzy przycisk od nowa, a fokus ma na nim zostać.
        page.wait_for_function(
            """label => { const e = document.activeElement;
              return e.ariaLabel === label && e.ariaPressed === 'true' && e.matches(':focus-visible'); }""",
            arg=f"Motyw: {HOUSES[house].name}",
        )


def test_menu_link_keeps_focus_after_enter(open_app):
    page = open_app()
    page.locator(f"{SEL_MENU} a").first.focus()
    for step, title in (("Tab", "Postacie"), ("Tab", "Zaklęcia i eliksiry"), ("Shift+Tab", "Postacie")):
        page.keyboard.press(step)
        page.keyboard.press("Enter")
        page.wait_for_function("title => document.title.startsWith(title)", arg=f"{title} ·")
        wait_ready(page)
        # Streamlit tworzy link od nowa, a fokus ma na nim zostać.
        page.wait_for_function(
            """title => { const e = document.activeElement;
              return e.textContent.trim() === title && e.ariaCurrent === 'page' && e.matches(':focus-visible'); }""",
            arg=title,
            timeout=5_000,
        )


def test_mouse_click_elsewhere_does_not_bring_focus_back(open_app):
    page = open_app()
    page.get_by_role("button", name="Motyw: Slytherin").click()
    _expect_house(page, "slytherin")
    page.locator(f"{SEL_PAGE} h1").click()
    page.evaluate("document.activeElement.blur()")
    page.locator(f"{SEL_MENU} a").nth(1).evaluate("e => e.click()")
    page.wait_for_function("document.title.startsWith('Postacie')")
    wait_ready(page)
    assert page.evaluate("document.activeElement.closest('button')") is None


def test_skip_link_moves_focus_past_the_header(open_app):
    page = open_app("postacie")
    url = page.url
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    content = page.locator(SEL_PAGE)
    page.wait_for_function("s => document.activeElement === document.querySelector(s)", arg=SEL_PAGE)
    assert content.evaluate("e => [getComputedStyle(e).outlineStyle, getComputedStyle(e).outlineWidth]") == ["solid", "2px"]
    page.keyboard.press("Tab")
    assert not page.evaluate("s => document.querySelector(s).contains(document.activeElement)", SEL_HEADER)
    assert page.url == url


def test_skip_link_is_in_polish(open_app):
    page = open_app()
    page.keyboard.press("Tab")
    link = page.locator(f"{SEL_SKIP}:focus")
    assert link.get_attribute("aria-label") == SKIP_LABEL
    # Odnośnik leży na ciemnym nagłówku.
    assert link.evaluate("e => [getComputedStyle(e).outlineWidth, getComputedStyle(e).outlineColor]") == [
        "2px",
        _rgb(COMMON["on_dark"]),
    ]
    assert link.evaluate("e => getComputedStyle(e).fontSize") == "0px"
    assert SKIP_LABEL in link.evaluate("e => getComputedStyle(e, '::after').content")


def test_browser_uses_only_local_resources_without_console_errors(browser, app_url):
    with browser.new_context(viewport={"width": 1600, "height": 1000}) as context:
        page = context.new_page()
        requests, failed, messages = [], [], []
        page.on("request", lambda request: requests.append(request.url))
        # Na podstronie Streamlit sam sprawdza, czy aplikacja nie stoi pod jej adresem
        # (/postacie/_stcore/...). Te odpowiedzi 404 są normalne.
        page.on("response", lambda r: failed.append(r.url) if r.status >= 400 and "/_stcore/" not in r.url else None)
        page.on("console", lambda m: messages.append(m.text)
                if m.type in ("error", "warning") and "/_stcore/" not in m.location["url"] else None)  # fmt: skip
        page.on("pageerror", lambda error: messages.append(str(error)))
        open_page(page, app_url, "postacie", "ravenclaw")
        loaded = page.evaluate("[...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family)")
    assert {"Gelasio", "Inter"} <= {family.strip('"') for family in loaded}
    assert any(url.endswith("/app/static/icons/moon.svg") for url in requests)
    assert [url for url in requests if not url.startswith((app_url, "data:", "blob:"))] == []
    assert failed == []
    assert messages == []


# --- tools/screenshot.py ----------------------------------------------------


def test_screenshot_covers_scrolled_content_and_detects_overflow(browser, tmp_path):
    script = tmp_path / "large_app.py"
    script.write_text(
        "import streamlit as st\n"
        "from km import theme, ui\n"
        "theme.inject_css()\n"
        "st.html('<div style=\"width:2000px;height:3000px\">Duża</div>')\n"
        "ui.footer()\n",
        encoding="utf-8",
    )
    target = tmp_path / "large.png"
    with serve(script) as url, browser.new_context(viewport={"width": 1280, "height": 1000}) as context:
        page = context.new_page()
        page.goto(url)
        page.wait_for_selector(SEL_FOOTER)
        wait_ready(page)
        assert scroll_width(page) >= 2000
        screenshot_full(page, target)
    height = int.from_bytes(target.read_bytes()[20:24])  # nagłówek IHDR pliku PNG
    assert height > 3000


def test_screenshot_tool_reports_missing_files(tmp_path):
    stale = tmp_path / "home-slytherin-1280.png"
    stale.write_bytes(b"stary zrzut")
    argv = ["--page", "home", "--house", "slytherin", "--width", "1280", "--out", str(tmp_path)]
    command = [sys.executable, str(ROOT / "tools/screenshot.py"), *argv, "--url", "http://127.0.0.1:9"]
    result = subprocess.run(command, capture_output=True, timeout=120)
    assert result.returncode == 1
    assert b"home-slytherin-1280.png" in result.stderr
    assert not stale.exists()

"""Funkcje tekstu, elementy wspólne i lista wyboru."""

import textwrap

import pytest
from streamlit.testing.v1 import AppTest

from km.theme import SEL_APP, SEL_PILLS
from km.ui import icon, normalize, plural, sample_text, sort_key_pl, title_lines, volume_squares


def test_sort_key_pl_follows_the_polish_alphabet():
    names = ["Żaba", "Zenon", "Źrebak", "Łucja", "Luna", "Marek", "Ćma", "Cyryl", "Dawid", "ósmy", "Oskar", "Ądam", "Adam"]
    assert sorted(names, key=sort_key_pl) == [
        "Adam", "Ądam", "Cyryl", "Ćma", "Dawid", "Luna", "Łucja", "Marek", "Oskar", "ósmy", "Zenon", "Źrebak", "Żaba",
    ]  # fmt: skip


def test_sort_key_pl_handles_case_spaces_and_foreign_letters():
    assert sorted(["ANNA", "adam", "Adam B", "Adam"], key=sort_key_pl)[-1] == "ANNA"
    assert sorted(["Annabel", "Anna Z"], key=sort_key_pl) == ["Anna Z", "Annabel"]
    assert sorted(["Fz", "Fé", "Fa"], key=sort_key_pl) == ["Fa", "Fé", "Fz"]


def test_normalize():
    assert normalize("łódź") == normalize("LODZ") == "lodz"
    assert normalize("Hermióna") == normalize("hermiona")
    assert normalize("  Zażółć   gęślą JAŹŃ ") == "zazolc gesla jazn"
    assert normalize("") == ""


@pytest.mark.parametrize(
    ("numbers", "form"),
    [
        ([1], "stop"),
        ([0, 2, 5, 11, 21, 101], "stops"),
    ],
)
def test_plural(numbers, form):
    for n in numbers:
        assert plural(n, "stop", "stops") == form, n


@pytest.mark.parametrize(
    ("title", "lines"),
    [
        ("Goblet of Fire", ["Goblet", "of Fire"]),
        ("Order of the Phoenix", ["Order of", "the Phoenix"]),
        ("Deathly Hallows", ["Deathly", "Hallows"]),
        ("Quidditch", ["Quidditch"]),
    ],
)
def test_title_lines(title, lines):
    assert title_lines(title) == lines


def test_icon_points_to_a_local_file():
    assert "app/static/icons/moon.svg" in icon("moon", 26, "var(--km-a)")
    with pytest.raises(ValueError):
        icon("../moon")


def test_volume_squares_describe_every_volume():
    html = volume_squares([1, 7])
    assert html.count('role="img"') == 7
    assert 'aria-label="Book 1: appears"' in html
    assert 'aria-label="Book 2: does not appear"' in html


def test_sample_text():
    detail = "a full vial is 500 points"
    assert sample_text({"is_sample": True}) == "Sample data"
    assert sample_text({"is_sample": True}, detail) == "Sample data, a full vial is 500 points"
    assert sample_text({"is_sample": False}, detail) == "A full vial is 500 points"
    assert sample_text({"is_sample": False}) == ""


SHARED_APP = """
import streamlit as st
from km import theme, ui

st.session_state.setdefault("choice", "a")
def choose(value): st.session_state["choice"] = value
def clear(): st.session_state["choice"] = None

theme.inject_css()
ui.page_header("Tytuł <b>", "Opis **3** <i>osób</i>")
ui.filter_pills("tt", [ui.Pill(None, "All"), ui.Pill("a", "A", house="gryffindor")],
                st.session_state["choice"], choose)
if st.session_state["choice"]:
    ui.volume_book("tt", 3, clear)
else:
    ui.empty_state("tt", "Pusto", "Pokaż", lambda: choose("a"))
ui.sample_note({"is_sample": True})
ui.sample_note({"is_sample": False})
ui.filter_pills("right", [ui.Pill(None, "Prawa"), ui.Pill("b", "Skrajna")], None, choose, align="right")
ui.sample_note({"is_sample": True}, "opis <i>")
note = st.components.v2.component("tt_note", html='<p class="km-sample">Podpis w komponencie</p>', css=ui.COMPONENT_CSS)
note(key="tt_note")
st.html(f"<style>.st-key-tt_icon button::before {{ content: ''; width: 20px; height: 20px;"
        f" background: currentColor; {theme.icon_mask('arrow-up')} }}</style>")
st.button("W górę", key="tt_icon")
ui.sync_aria()
"""


def test_shared_elements_keep_state_outside_widgets():
    at = AppTest.from_string(SHARED_APP).run()
    assert not at.exception
    html = "".join(element.proto.body for element in at.html)
    assert "Tytuł &lt;b&gt;" in html and "<strong>3</strong> &lt;i&gt;" in html
    assert html.count("Sample data") == 2
    assert "Sample data, opis &lt;i&gt;" in html

    assert at.button(key="tt_close_volume").label == "Close Prisoner of Azkaban"
    at.button(key="tt_close_volume").click().run()
    assert at.session_state["choice"] is None
    at.button(key="km_reset_tt").click().run()
    assert at.session_state["choice"] == "a"
    at.button(key="km_pill_tt_all").click().run()
    assert at.session_state["choice"] is None
    at.button(key="km_pill_tt_a_dot_gryffindor").click().run()
    assert at.session_state["choice"] == "a"


def test_shared_elements_in_the_browser(browser, tmp_path):
    from tools.screenshot import serve, wait_ready

    script = tmp_path / "shared_app.py"
    script.write_text(SHARED_APP, encoding="utf-8")
    with serve(script) as url, browser.new_context() as context:
        page = context.new_page()
        page.goto(url)
        pills = page.get_by_role("button", name="All"), page.get_by_role("button", name="A", exact=True)
        pills[1].wait_for()
        wait_ready(page)
        assert [pill.get_attribute("aria-pressed") for pill in pills] == ["false", "true"]
        assert pills[1].evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(101, 21, 25)"
        assert pills[1].evaluate("e => getComputedStyle(e, '::before').width") == "10px"
        pills[0].click()
        page.get_by_text("Pusto").wait_for()
        page.wait_for_function("e => e.getAttribute('aria-pressed') === 'true'", arg=pills[0].element_handle())

        # Wybór klawiaturą nie gubi fokusu, choć Streamlit tworzy przycisk od nowa.
        for key, name in (("Enter", "A"), ("Space", "All")):
            page.keyboard.press("Tab" if name == "A" else "Shift+Tab")
            page.keyboard.press(key)
            page.wait_for_function(
                """name => { const e = document.activeElement;
                  return e.textContent.trim() === name && e.ariaPressed === 'true' && e.matches(':focus-visible'); }""",
                arg=name,
            )

        # Pigułki wyrównane do prawej kończą się na krawędzi swojego rzędu.
        row = page.locator(SEL_PILLS).nth(1).bounding_box()
        last = page.get_by_role("button", name="Skrajna").bounding_box()
        assert last["x"] + last["width"] == pytest.approx(row["x"] + row["width"], abs=1)
        assert page.get_by_role("button", name="Prawa").bounding_box()["x"] > row["x"] + 100

        # Podpis wygląda tak samo na stronie i w komponencie.
        for text in ("Sample data, opis <i>", "Podpis w komponencie"):
            style = page.get_by_text(text).evaluate("e => [getComputedStyle(e).fontSize, getComputedStyle(e).color]")
            assert style == ["12.5px", "rgb(95, 86, 78)"], text
        mask = page.get_by_role("button", name="W górę").evaluate("e => getComputedStyle(e, '::before').maskImage")
        assert "/app/static/icons/arrow-up.svg" in mask


LIST_APP = """
import streamlit as st
from km.components.pick_list import PickRow, pick_list
from km.theme import inject_css

inject_css()
st.session_state.setdefault("chosen", "osoba-250")
def choose(row_id): st.session_state["chosen"] = row_id

rows = [PickRow(f"osoba-{n}", f"Osoba <b>{n}</b>", "Gryffindor", "ON", "#A3262A", "#FFFFFF") for n in range(300)]
if st.button("Parzyste"):
    st.session_state["even"] = True
if st.session_state.get("even"):
    rows = rows[::2]
result = pick_list(rows, st.session_state["chosen"], key="tt_list", label="Osoby", height=400, on_pick=choose)
st.text(f"Wybrano: {result}")
"""


def test_pick_list_is_one_element():
    at = AppTest.from_string(LIST_APP).run()
    assert not at.exception
    assert len(at.get("bidi_component")) == 1
    assert at.text[0].value == "Wybrano: osoba-250"


def test_pick_list_with_mouse_and_keyboard(browser, tmp_path):
    from tools.screenshot import serve

    script = tmp_path / "list_app.py"
    script.write_text(textwrap.dedent(LIST_APP), encoding="utf-8")
    with serve(script) as url, browser.new_context() as context:
        page = context.new_page()
        page.goto(url)
        group = page.get_by_role("group", name="Osoby")
        selected = group.locator('[aria-current="true"]')

        def expect_selected(number):
            page.get_by_text(f"Wybrano: osoba-{number}", exact=True).wait_for()
            page.wait_for_function(
                "([list, id]) => list.querySelector('[aria-current]')?.dataset.id === id",
                arg=[group.element_handle(), f"osoba-{number}"],
            )
            box, row = group.bounding_box(), selected.bounding_box()
            assert selected.count() == 1
            assert box["y"] <= row["y"] and row["y"] + row["height"] <= box["y"] + box["height"]

        expect_selected(250)
        assert group.locator("button").count() == 300
        assert group.locator("b").count() == 0  # dane wstawione jako tekst

        # Mysz.
        group.locator('[data-id="osoba-3"]').click()
        expect_selected(3)

        # Klawiatura: strzałki przenoszą tylko fokus, Enter wybiera, fokus zostaje.
        for _ in range(20):
            page.keyboard.press("ArrowDown")
        page.keyboard.press("ArrowUp")
        assert "osoba-3" in page.locator(SEL_APP).inner_text()
        page.keyboard.press("Enter")
        expect_selected(22)
        page.keyboard.press("End")
        page.keyboard.press("Space")
        expect_selected(299)
        page.keyboard.press("Home")
        page.keyboard.press("Enter")
        expect_selected(0)

        # Zmiana wierszy zachowuje wybór i jego widoczność.
        group.locator('[data-id="osoba-200"]').click()
        expect_selected(200)
        page.get_by_role("button", name="Parzyste").click()
        page.wait_for_function("list => list.querySelectorAll('button').length === 150", arg=group.element_handle())
        expect_selected(200)

        # Jeden przystanek tabulatora na całą listę.
        assert group.locator('button[tabindex="0"]').count() == 1

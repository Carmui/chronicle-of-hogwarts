"""Strona główna: półka z tomami, wyszukiwarka, punkty domów, koperta i mini mapa."""

from html import escape

import streamlit as st

from km.components.bookshelf import bookshelf
from km.components.drawers import Drawer, drawers
from km.components.envelope import envelope
from km.components.house_vials import FULL, house_vials
from km.components.mini_map import mini_map
from km.data import load_characters, load_geo, load_houses, load_places, load_potions, load_spells, load_volumes
from km.theme import SEL_INPUT, icon_mask
from km.ui import normalize, page_header, plural_pl, sample_note, sort_key_pl

MAX_RESULTS = 8
RESULT_LABELS = {"character": "Postać", "spell": "Zaklęcie", "potion": "Eliksir"}

# Od 1280 px szerokości strona mieści się w oknie o wysokości od 880 px. `--ho-fit` to zapas
# ponad to minimum, który dzielą między siebie książki, probówki, mapa i odstępy.
# Panel mapy sięga krawędzi okna, więc układ odejmuje marginesy strony, a lewa kolumna dodaje je z powrotem.
CSS = f"""
.st-key-ho_layout {{
  display: grid; grid-template-columns: minmax(0, 1fr) 510px; align-items: stretch; gap: 0; min-height: calc(100vh - 76px);
  width: calc(100% + 2 * var(--km-gutter)); max-width: none;
  margin: calc(-1 * var(--km-page-top)) calc(-1 * var(--km-gutter)) calc(-1 * var(--km-gutter));
}}
.st-key-ho_layout > *, .st-key-ho_layout > * > * {{ width: 100% !important; min-width: 0; max-width: none; }}
.st-key-ho_content {{ padding: var(--km-page-top) var(--km-gutter) var(--ho-bottom, var(--km-gutter)); gap: var(--ho-gap, 32px); }}
.st-key-ho_panel {{
  height: 100%; padding: var(--km-page-top) var(--km-gutter) var(--ho-bottom, var(--km-gutter)); gap: 16px;
  background: linear-gradient(var(--km-d), var(--km-dd));
}}
.st-key-ho_panel h2 {{ font-size: 27px; color: var(--km-on-dark); }}
.st-key-ho_panel p {{ margin: 6px 0 0; font-size: 16px; color: var(--km-on-dark); }}

.st-key-ho_top {{ justify-content: space-between; align-items: flex-start; flex-wrap: nowrap; gap: 24px; }}
.st-key-ho_search_box {{ position: relative; width: 320px; flex: none; margin-top: 6px; }}
.st-key-ho_top > :has(> .st-key-ho_search_box) {{ width: auto; flex: none; }}
.st-key-ho_search {SEL_INPUT} {{ height: 44px; padding-left: 32px; border-radius: 999px; position: relative; }}
.st-key-ho_search {SEL_INPUT}::before {{
  content: ""; position: absolute; left: 16px; top: 11px; width: 20px; height: 20px;
  background: var(--km-ink2); {icon_mask("search")}
}}
/* Lista leży nad półką, żeby pisanie nie przesuwało strony. */
:has(> .st-key-ho_results) {{ position: absolute; top: 52px; left: 0; right: 0; z-index: 10; }}
.st-key-ho_results {{
  gap: 0; padding: 6px; background: var(--km-card); border: 1px solid var(--km-line); border-radius: 16px;
}}
.st-key-ho_results p {{ margin: 0; padding: 10px 12px; font-size: 15px; }}
[class*="st-key-ho_result_"] button {{
  width: 100%; justify-content: space-between; gap: 12px; padding: 8px 12px; text-align: left; color: var(--km-ink);
}}
[class*="st-key-ho_result_"] button p {{ padding: 0; }}
[class*="st-key-ho_result_"] button > :first-child {{ flex: 1; justify-content: flex-start; }}
[class*="st-key-ho_result_"] button::after {{
  flex: none; padding: 2px 10px; border: 1px solid var(--km-line); border-radius: 999px;
  background: var(--km-bg); font-size: 12.5px; font-weight: 400; color: var(--km-ink2);
}}
[class*="st-key-ho_result_character"] button::after {{ content: "{RESULT_LABELS["character"]}"; }}
[class*="st-key-ho_result_spell"] button::after {{ content: "{RESULT_LABELS["spell"]}"; }}
[class*="st-key-ho_result_potion"] button::after {{ content: "{RESULT_LABELS["potion"]}"; }}

.st-key-ho_shelf {{ gap: 0; margin-top: calc(-1 * var(--ho-gap, 32px) + 4px); }}
/* Stała wysokość wiersza: zmienia się tylko treść zdania, półka stoi w miejscu. */
.st-key-ho_shelf_top {{ align-items: center; flex: none; min-height: 38px; height: 38px; }}
/* Szuflady zaczynają się zaraz pod listwą półki, w miejscu jej cienia. */
.st-key-ho_drawers {{ position: relative; margin-top: -16px; }}
.st-key-ho_shelf p {{ margin: 0; font-size: 16px; line-height: 1.5; }}
.st-key-ho_shelf p strong {{ color: var(--km-t); }}

.st-key-ho_cards {{ display: grid; grid-template-columns: 45fr 55fr; gap: 24px; align-items: stretch; }}
.st-key-ho_cards > *, .st-key-ho_cards > * > * {{ width: 100% !important; min-width: 0; max-width: none; }}
.st-key-ho_points {{
  height: 100%; padding: var(--ho-card-padding, 24px) 24px; gap: 16px;
  background: var(--km-card); border: 1px solid var(--km-line); border-radius: 20px;
}}

@media (min-width: 1280px) {{
  .st-key-ho_layout {{
    --ho-fit: clamp(0px, 100vh - 880px, 174px);
    --ho-book-height: calc(197px + .41 * var(--ho-fit));
    --ho-vial-height: calc(130px + .34 * var(--ho-fit));
    --ho-gap: calc(16px + .09 * var(--ho-fit));
    --ho-card-padding: calc(18px + .035 * var(--ho-fit));
    --ho-bottom: calc(24px + .09 * var(--ho-fit));
    --ho-map-width: calc(340px + .25 * var(--ho-fit));
    --ho-row-padding: calc(5px + .017 * var(--ho-fit));
  }}
}}
@media (max-width: 1439.98px) {{
  .st-key-ho_layout {{ grid-template-columns: minmax(0, 1fr) 420px; }}
  .st-key-ho_panel {{ padding-left: 32px; padding-right: 32px; }}
  .st-key-ho_top {{ gap: 16px; }}
  .st-key-ho_cards {{ grid-template-columns: 1fr 1fr; }}
}}
@media (max-width: 1279.98px) {{
  .st-key-ho_layout {{ grid-template-columns: minmax(0, 1fr); }}
  .st-key-ho_panel {{ padding-left: var(--km-gutter); padding-right: var(--km-gutter); }}
}}
@media (max-width: 899.98px) {{
  .st-key-ho_top {{ flex-direction: column; }}
  .st-key-ho_top > :has(> .st-key-ho_search_box) {{ width: 100%; }}
  .st-key-ho_search_box {{ width: 100%; max-width: 320px; }}
  .st-key-ho_cards {{ grid-template-columns: minmax(0, 1fr); }}
  .st-key-ho_points {{ padding: 20px 12px; }}
}}
"""


# --- Obliczenia ---------------------------------------------------------------


def spells_in(spells: list[dict], volume: int | None) -> list[dict]:
    """Zaklęcia użyte w wybranym tomie. Bez tomu wszystkie."""
    if volume is None:
        return spells
    return [spell for spell in spells if spell["uses_by_volume"] and spell["uses_by_volume"][volume - 1] > 0]


def counts(characters: list[dict], spells: list[dict], potions: list[dict], volume: int | None) -> tuple[int, int]:
    """Liczba postaci oraz zaklęć i eliksirów, także w wybranym tomie."""
    spells = spells_in(spells, volume)
    if volume is not None:
        characters = [person for person in characters if volume in person["volumes"]]
        potions = [potion for potion in potions if volume in potion["volumes"]]
    return len(characters), len(spells) + len(potions)


def search(query: str, characters: list[dict], spells: list[dict], potions: list[dict]) -> list[tuple[str, dict]]:
    """Wyniki jako pary (typ, rekord). Najpierw nazwy ze słowem, które zaczyna się od zapytania."""
    text = normalize(query)
    if not text:
        return []
    found = []
    for kind, items in (("character", characters), ("spell", spells), ("potion", potions)):
        for item in items:
            name = normalize(item["name"])
            if text in name:
                starts_word = f" {text}" in f" {name}"
                found.append((not starts_word, sort_key_pl(item["name"]), kind, item))
    found.sort(key=lambda row: row[:3])
    return [(kind, item) for _, _, kind, item in found[:MAX_RESULTS]]


# --- Zmiany stanu -------------------------------------------------------------


def toggle_volume(volume: int) -> None:
    current = st.session_state["volume"]
    st.session_state["volume"] = None if volume == current else volume


def open_view(path: str) -> None:
    st.switch_page(path, query_params={"dom": st.session_state["house"]})


def open_result(kind: str, item_id: str) -> None:
    if kind == "character":
        st.session_state["character_id"] = item_id
        open_view("views/characters.py")
    else:
        st.session_state["spell_id"] = f"potion:{item_id}" if kind == "potion" else item_id
        open_view("views/spells.py")


# --- Elementy -----------------------------------------------------------------


def top_row(characters: list[dict], spells: list[dict], potions: list[dict]) -> None:
    with st.container(key="ho_top", horizontal=True):
        page_header("Co dziś otwieramy?")
        with st.container(key="ho_search_box"):
            query = st.text_input(
                "Szukaj postaci lub zaklęcia",
                key="ho_search",
                placeholder="Szukaj postaci lub zaklęcia",
                label_visibility="collapsed",
                live=True,
            )
            if query.strip():
                # Strona Zaklęcia pokazuje tylko zaklęcia z wybranego tomu, więc innych nie podpowiadamy.
                search_results(search(query, characters, spells_in(spells, st.session_state["volume"]), potions))


def search_results(results: list[tuple[str, dict]]) -> None:
    with st.container(key="ho_results"):
        if not results:
            st.html("<p>Nie ma takiej postaci ani zaklęcia</p>")
        for kind, item in results:
            if st.button(item["name"], key=f"ho_result_{kind}_{item['id']}", type="tertiary", width="stretch"):
                open_result(kind, item["id"])


def shelf(volumes: list[dict]) -> None:
    selected = st.session_state["volume"]
    text = "Im grubszy tom, tym więcej rozdziałów. Kliknij grzbiet, żeby filtrować cały dashboard."
    if selected is not None:
        title = next(volume["short_title"] for volume in volumes if volume["id"] == selected)
        text = f"Postacie i zaklęcia są teraz tylko z tomu <strong>{escape(title)}</strong>."
    with st.container(key="ho_shelf_top", horizontal=True):
        st.html(f"<p>{text}</p>")
    bookshelf(volumes, selected, key="ho_books", on_pick=toggle_volume)


def drawer_row(characters: list[dict], spells: list[dict], potions: list[dict], places: list[dict]) -> None:
    people, magic = counts(characters, spells, potions, st.session_state["volume"])
    picked = drawers(
        [
            Drawer("views/characters.py", people, plural_pl(people, "postać", "postacie", "postaci"), "Postacie"),
            Drawer(
                "views/spells.py",
                magic,
                plural_pl(magic, "zaklęcie i eliksir", "zaklęcia i eliksiry", "zaklęć i eliksirów"),
                "Zaklęcia i eliksiry",
            ),
            Drawer(
                "views/map.py",
                len(places),
                f"{plural_pl(len(places), 'miejsce', 'miejsca', 'miejsc')} na mapie",
                "Mapa miejsc",
            ),
        ],
        key="ho_drawers",
    )
    if picked:
        open_view(picked)


def cards() -> None:
    houses, meta = load_houses()
    with st.container(key="ho_cards"):
        with st.container(key="ho_points"):
            st.html("<h2>Punkty domów</h2>")
            house_vials(houses, key="ho_vials")
            sample_note(meta, f"pełna fiolka to {FULL} punktów")
        if envelope(key="ho_envelope"):
            open_view("views/quiz.py")


def map_panel(places: list[dict]) -> None:
    land, _ = load_geo()
    with st.container(key="ho_panel"):
        st.html("<h2>Gdzie kręcono magię</h2><p>Plany filmowe w Wielkiej Brytanii</p>")
        if place_id := mini_map(land, places, key="ho_map"):
            st.session_state["place_id"] = place_id
            open_view("views/map.py")


def main() -> None:
    characters, _ = load_characters()
    spells, _ = load_spells()
    potions, _ = load_potions()
    places, _ = load_places()
    volumes, _ = load_volumes()

    st.html(f"<style>{CSS}</style>")
    with st.container(key="ho_layout"):
        with st.container(key="ho_content"):
            top_row(characters, spells, potions)
            with st.container(key="ho_shelf"):
                shelf(volumes)
                drawer_row(characters, spells, potions, places)
            cards()
        map_panel(places)


main()

"""Zaklęcia i eliksiry: spis, otwarta księga i szafka z eliksirami."""

from html import escape
from urllib.parse import quote

import streamlit as st

from km.components.pick_list import PickRow, pick_list
from km.components.potion_shelf import potion_shelf
from km.components.spellbook import potion_html, spell_html, spellbook
from km.data import load_characters, load_potions, load_spells, load_volumes
from km.theme import COMMON, get_house
from km.ui import Pill, empty_state, filter_pills, icon, page_header, sort_key_pl

POTION = "potion:"  # przedrostek eliksiru w `spell_id`
CATEGORIES = {
    "defensive": "Obronne",
    "utility": "Użytkowe",
    "transfiguration": "Transmutacja",
    "unforgivable": "Niewybaczalne",
}

# Od 1280 px szerokości strona mieści się w oknie o wysokości od 880 px: przewija się tylko spis.
# Nad kolumnami jest 209 px, pod nimi 24 px. `--sp-height` to wysokość kolumn.
CSS = """
.st-key-sp_top { position: relative; justify-content: space-between; align-items: flex-start; gap: 16px 24px; min-height: 85px; }
/* Filtr tomu: mała otwarta książka jak na Postaciach. Przezroczysty przycisk zajmuje ją całą. */
.st-key-sp_volume { width: 204px; height: 84px; gap: 0; position: relative; }
.st-key-sp_volume .book { position: relative; width: 100%; height: 84px; color: var(--km-ink2); white-space: nowrap;
  background: center / 100% 100% no-repeat; filter: drop-shadow(0 3px 4px rgb(43 38 34 / .3));
}
.st-key-sp_volume .page {
  position: absolute; top: 8px; bottom: 10px; width: 43%; display: flex; flex-direction: column;
  align-items: center; justify-content: center; text-align: center; font: 500 12.5px/1.1 Inter, sans-serif;
}
.st-key-sp_volume .page:first-of-type { left: 4.5%; }
.st-key-sp_volume .page:last-of-type { right: 4.5%; }
.st-key-sp_volume .number { font: 700 34px/1 Gelasio, serif; font-variant-numeric: lining-nums; color: var(--km-t); }
.st-key-sp_volume .name { font: 700 13.5px/1.2 Gelasio, serif; color: var(--km-t); }
.st-key-sp_volume .close {
  position: absolute; top: -7px; right: -9px; width: 26px; height: 26px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center; color: var(--km-on-dark);
  background: var(--km-t); border: 2px solid var(--km-card); box-shadow: 0 2px 4px rgb(43 38 34 / .35);
}
.st-key-sp_volume:hover .close { background: var(--km-d); }
.st-key-sp_close_volume, .st-key-sp_close_volume * { position: absolute; inset: 0; width: 100% !important; height: 100%; }
/* Także pod kursorem i po kliknięciu, bo tło przycisku zakryłoby książkę. */
.st-key-sp_close_volume button:is(*, :hover, :focus, :active) {
  min-height: 0; padding: 0; background: none !important; border: 0 !important; box-shadow: none !important;
}
.st-key-sp_close_volume button * { color: transparent !important; overflow: hidden; }

.st-key-sp_layout { display: grid; grid-template-columns: minmax(0, 1fr); gap: 24px; align-items: start; }
.st-key-sp_layout > *, .st-key-sp_layout > * > * { width: 100% !important; min-width: 0; max-width: none; }
.st-key-sp_side { gap: 10px; --sp-list-height: 260px; }
.st-key-sp_book { --sp-book-height: 580px; }
.st-key-sp_shelf { --sp-shelf-height: 162px; }

@media (min-width: 1280px) {
  .st-key-sp_volume { position: absolute; top: -2px; left: 416px; width: 156px; }
  .st-key-sp_volume .page { width: 45%; }
  .st-key-sp_volume .page:first-of-type { left: 3%; }
  .st-key-sp_volume .page:last-of-type { right: 3%; }
  .st-key-sp_volume .name { font-size: 12.5px; }
  .st-key-sp_layout {
    --sp-height: max(647px, calc(100vh - 233px)); margin-bottom: calc(24px - var(--km-gutter));
    grid-template-columns: 270px minmax(0, 1fr); gap: 14px 24px;
  }
  .st-key-sp_layout > :nth-child(1) { grid-row: 1 / span 2; }
  .st-key-sp_side { --sp-list-height: calc(var(--sp-height) - 39px); }
  .st-key-sp_book { --sp-book-height: calc(var(--sp-height) - 162px); }
  .st-key-sp_shelf { --sp-shelf-height: 148px; }
}
@media (min-width: 1536px) {
  .st-key-sp_volume { left: 450px; width: 204px; }
  .st-key-sp_volume .page { width: 43%; }
  .st-key-sp_volume .name { font-size: 13.5px; }
  .st-key-sp_layout { grid-template-columns: 300px minmax(0, 1fr) 340px; gap: 32px; }
  .st-key-sp_layout > :nth-child(1) { grid-row: auto; }
  .st-key-sp_book { --sp-book-height: var(--sp-height); }
  .st-key-sp_shelf { --sp-shelf-height: var(--sp-height); }
}
@media (max-width: 899.98px) {
  .st-key-sp_top { flex-direction: column; }
  .st-key-sp_filters > * > * { justify-content: flex-start; }
}
"""

# Rysunek książki z Postaci (views/characters.py): oprawa, kartki, dwie strony i cień w zgięciu.
BOOK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 316 210" preserveAspectRatio="none">
<defs><linearGradient id="f"><stop offset="0" stop-color="#2B2622" stop-opacity="0"/>
<stop offset=".5" stop-color="#2B2622" stop-opacity=".26"/><stop offset="1" stop-color="#2B2622" stop-opacity="0"/></linearGradient></defs>
<path d="M4 12H312Q316 12 316 18V204Q316 210 312 210H4Q0 210 0 204V18Q0 12 4 12Z" fill="{cover}"/>
<path d="M6 8Q95 -3 158 15Q221 -3 310 8V202Q221 191 158 206Q95 191 6 202Z" fill="#E6DAC0"/>
<path d="M9 5Q95 -5 158 12Q221 -5 307 5V197Q221 186 158 201Q95 186 9 197Z" fill="{card}"/>
<path d="M138 7Q148 9 158 12Q168 9 178 7V195Q168 197 158 201Q148 197 138 195Z" fill="url(#f)"/></svg>"""


# --- Obliczenia ---------------------------------------------------------------


def matching(spells: list[dict], category: str | None, volume: int | None) -> list[dict]:
    """Zaklęcia, które spełniają oba filtry, alfabetycznie."""
    found = [
        spell
        for spell in spells
        if (category is None or spell["category"] == category)
        and (volume is None or (spell["uses_by_volume"] and spell["uses_by_volume"][volume - 1] > 0))
    ]
    return sorted(found, key=lambda spell: sort_key_pl(spell["name"]))


def resolve(spell_id: str, spells: list[dict], potions: list[dict], found: list[dict]) -> str:
    """Co ma być otwarte: eliksir bez zmian, zaklęcie spoza filtra ustępuje pierwszemu z listy."""
    if spell_id.startswith(POTION) and spell_id.removeprefix(POTION) in {potion["id"] for potion in potions}:
        return spell_id
    known = {spell["id"] for spell in spells}
    if found and spell_id not in {spell["id"] for spell in found}:
        return found[0]["id"]
    return spell_id if spell_id in known else matching(spells, None, None)[0]["id"]


# --- Zmiany stanu -------------------------------------------------------------


def open_item(item_id: str) -> None:
    st.session_state["spell_id"] = item_id
    st.session_state["sp_opened"] = item_id


def open_potion(potion_id: str) -> None:
    open_item(POTION + potion_id)


def choose_category(category: str | None) -> None:
    st.session_state["sp_category"] = category


def clear_volume() -> None:
    st.session_state["volume"] = None


def clear_filters() -> None:
    choose_category(None)
    clear_volume()


# --- Elementy -----------------------------------------------------------------


def volume_book(volume: int) -> None:
    """Filtr tomu jako otwarta książka. Kliknięcie ją zamyka."""
    title = next(v["short_title"] for v in load_volumes()[0] if v["id"] == volume)
    with st.container(key="sp_volume"):
        image = quote(BOOK_SVG.format(cover=get_house().dd, card=COMMON["card"]))
        name = escape(title).replace(" ", "<br>", 1)
        st.html(
            f"""<div class="book" aria-hidden="true" style="background-image: url('data:image/svg+xml,{image}')">
            <div class="page"><span>Tom</span><span class="number">{volume}</span></div>
            <div class="page"><span class="name">{name}</span></div>
            <span class="close">{icon("close", 14)}</span></div>"""
        )
        st.button(f"Zamknij tom {title}", key="sp_close_volume", on_click=clear_volume)


def top_row(spells: list[dict], category: str | None, volume: int | None) -> None:
    with st.container(key="sp_top", horizontal=True):
        page_header("Zaklęcia i eliksiry", "Przewracaj strony księgi albo wybierz fiolkę z półki")
        if volume is not None:
            volume_book(volume)
        with st.container(key="sp_filters", width="content"):
            used = {spell["category"] for spell in spells}
            options = [Pill(None, "Wszystkie"), *(Pill(key, label) for key, label in CATEGORIES.items() if key in used)]
            filter_pills("sp_category", options, category, choose_category, align="right")


def main() -> None:
    spells, meta = load_spells()
    potions, _ = load_potions()
    characters, _ = load_characters()
    state = st.session_state
    # Zaklęcie wybrane w wyszukiwarce nie może zniknąć przez kategorię z poprzedniej wizyty.
    if state["spell_id"] != state.get("sp_opened"):
        choose_category(None)
    category, volume = state["sp_category"], state["volume"]
    found = matching(spells, category, volume)
    open_item(resolve(state["spell_id"], spells, potions, found))
    opened = state["spell_id"]
    potion = next((p for p in potions if POTION + p["id"] == opened), None)

    st.html(f"<style>{CSS}</style>")
    top_row(spells, category, volume)
    with st.container(key="sp_layout"):
        with st.container(key="sp_side"):
            st.html("<h2>Spis zaklęć</h2>")
            if found:
                pick_list(
                    [PickRow(spell["id"], spell["name"], spell["effect_short"]) for spell in found],
                    None if potion else opened,
                    key="sp_list",
                    label="Spis zaklęć",
                    height="var(--sp-list-height)",
                    on_pick=open_item,
                )
            else:
                empty_state("sp_none", "Żadne zaklęcie nie pasuje do filtrów", "Wyczyść filtry", clear_filters)
        if potion:
            html = potion_html(potion, potions)
        else:
            spell = next(spell for spell in spells if spell["id"] == opened)
            html = spell_html(spell, meta, {person["id"]: person for person in characters}, found)
        person_id = spellbook(html, key="sp_book", on_turn=open_potion if potion else open_item)
        potion_shelf(potions, potion["id"] if potion else None, key="sp_shelf", on_pick=open_potion)
    if person_id:
        state["character_id"] = person_id
        st.switch_page("views/characters.py", query_params={"dom": state["house"]})


main()

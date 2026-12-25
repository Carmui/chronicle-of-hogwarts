"""Postacie: lista z filtrami, sieć relacji i karta wybranej osoby."""

from html import escape
from urllib.parse import quote

import streamlit as st

from km.components.character_card import character_card
from km.components.pick_list import PickRow, pick_list
from km.components.relation_graph import affiliation, circle_colors, relation_graph
from km.data import load_characters, load_relations, load_volumes
from km.theme import COMMON, HOUSES, get_house
from km.ui import Pill, empty_state, filter_pills, icon, normalize, page_header, sort_key_pl

# Kolumny układa siatka, bo poniżej 1280 px karta ma stać pod siecią, a lista obok obu.
# Od 1280 px szerokości strona mieści się w oknie o wysokości od 880 px: przewija się tylko lista.
CSS = """
.st-key-ch_top { justify-content: space-between; align-items: flex-start; gap: 16px 24px; min-height: 90px; }
.st-key-ch_filters { gap: 10px; align-items: flex-end; }
/* Filtr tomu: mała otwarta książka. Przezroczysty przycisk zajmuje ją całą. */
.st-key-ch_top { position: relative; }
.st-key-ch_volume { width: 204px; height: 84px; gap: 0; position: relative; }
@media (min-width: 1280px) {
  .st-key-ch_volume { position: absolute; top: -2px; left: 300px; }
}
.st-key-ch_volume .book { position: relative; width: 204px; height: 84px; color: var(--km-ink2); white-space: nowrap;
  background: center / 100% 100% no-repeat; filter: drop-shadow(0 3px 4px rgb(43 38 34 / .3));
}
.st-key-ch_volume .page {
  position: absolute; top: 8px; bottom: 10px; width: 43%; display: flex; flex-direction: column;
  align-items: center; justify-content: center; text-align: center; font: 500 12px/1.1 Inter, sans-serif;
}
.st-key-ch_volume .page:first-of-type { left: 4.5%; }
.st-key-ch_volume .page:last-of-type { right: 4.5%; }
.st-key-ch_volume .number { font: 700 34px/1 Gelasio, serif; font-variant-numeric: lining-nums; color: var(--km-t); }
.st-key-ch_volume .name { font: 700 13.5px/1.2 Gelasio, serif; color: var(--km-t); }
.st-key-ch_volume .close {
  position: absolute; top: -7px; right: -9px; width: 26px; height: 26px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center; color: var(--km-on-dark);
  background: var(--km-t); border: 2px solid var(--km-card); box-shadow: 0 2px 4px rgb(43 38 34 / .35);
}
.st-key-ch_volume:hover .close { background: var(--km-d); }
.st-key-ch_close_volume, .st-key-ch_close_volume * { position: absolute; inset: 0; width: 100% !important; height: 100%; }
/* Także pod kursorem i po kliknięciu, bo tło przycisku zakryłoby książkę. */
.st-key-ch_close_volume button:is(*, :hover, :focus, :active) {
  min-height: 0; padding: 0; background: none !important; border: 0 !important; box-shadow: none !important;
}
.st-key-ch_close_volume button * { color: transparent !important; overflow: hidden; }
.st-key-ch_layout {
  display: grid; grid-template-columns: 292px minmax(0, 1fr) 372px; gap: 24px 56px; align-items: start; margin-top: 24px;
}
.st-key-ch_layout > *, .st-key-ch_layout > * > * { width: 100% !important; min-width: 0; max-width: none; }
.st-key-ch_side { gap: 12px; }
/* Od góry okna do listy jest 290 px, a pod nią zostaje margines strony. */
.st-key-ch_list { --ch-list-height: max(320px, calc(100vh - 290px - var(--km-gutter))); }
.st-key-ch_network { gap: 14px; }
.st-key-ch_network h2 { text-align: center; }

@media (min-width: 1280px) {
  /* Nad kolumnami jest 226 px, pod nimi 24 px. Lista ma nad sobą jeszcze wyszukiwarkę, a sieć tytuł, legendę i opis. */
  .st-key-ch_layout { margin-top: 12px; margin-bottom: calc(24px - var(--km-gutter)); }
  .st-key-ch_card { --ch-card-height: max(630px, calc(100vh - 226px - 24px)); }
  .st-key-ch_list { --ch-list-height: max(320px, calc(100vh - 278px - 24px)); }
  .st-key-ch_network { gap: 10px; --ch-stage-height: max(440px, calc(100vh - 402px)); }
}
/* Mniejszy odstęp zostawia sieci pole 600 px przy oknie 1440 px. */
@media (max-width: 1535.98px) {
  .st-key-ch_layout { column-gap: 48px; }
}
/* Węższe kolumny zostawiają sieci najmniejsze pole, 520 px. */
@media (max-width: 1439.98px) {
  .st-key-ch_layout { grid-template-columns: 252px minmax(0, 1fr) 356px; column-gap: 32px; }
}
@media (max-width: 1279.98px) {
  .st-key-ch_layout { grid-template-columns: 292px minmax(0, 1fr); column-gap: 48px; }
  .st-key-ch_layout > :nth-child(1) { grid-row: 1 / span 2; }
  .st-key-ch_layout > :nth-child(3) { grid-column: 2; }
}
/* Węższa lista zostawia sieci najmniejsze pole, 520 px. */
@media (max-width: 999.98px) {
  .st-key-ch_layout { grid-template-columns: 252px minmax(0, 1fr); }
}
@media (max-width: 899.98px) {
  .st-key-ch_top { flex-direction: column; }
  .st-key-ch_filters { align-items: flex-start; }
  .st-key-ch_filters > * > * { justify-content: flex-start; }
  .st-key-ch_layout { grid-template-columns: minmax(0, 1fr); }
  .st-key-ch_layout > :nth-child(n) { grid-row: auto; grid-column: 1; }
  .st-key-ch_list { --ch-list-height: 320px; }
}
"""


# Oprawa, blok kartek, dwie strony i cień w zgięciu. `st.html` usuwa znaczniki SVG, więc rysunek jest tłem.
BOOK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 316 210" preserveAspectRatio="none">
<defs><linearGradient id="f"><stop offset="0" stop-color="#2B2622" stop-opacity="0"/>
<stop offset=".5" stop-color="#2B2622" stop-opacity=".26"/><stop offset="1" stop-color="#2B2622" stop-opacity="0"/></linearGradient></defs>
<path d="M4 12H312Q316 12 316 18V204Q316 210 312 210H4Q0 210 0 204V18Q0 12 4 12Z" fill="{cover}"/>
<path d="M6 8Q95 -3 158 15Q221 -3 310 8V202Q221 191 158 206Q95 191 6 202Z" fill="#E6DAC0"/>
<path d="M9 5Q95 -5 158 12Q221 -5 307 5V197Q221 186 158 201Q95 186 9 197Z" fill="{card}"/>
<path d="M138 7Q148 9 158 12Q168 9 178 7V195Q168 197 158 201Q148 197 138 195Z" fill="url(#f)"/></svg>"""


# --- Zmiany stanu (callbacki) -------------------------------------------------


def choose_character(character_id: str) -> None:
    st.session_state["character_id"] = character_id


def choose_house(house: str | None) -> None:
    st.session_state["character_house_filter"] = house


def clear_volume() -> None:
    st.session_state["volume"] = None


def clear_filters() -> None:
    choose_house(None)
    clear_volume()
    st.session_state["ch_search"] = ""


# --- Elementy -----------------------------------------------------------------


def matching(characters: list[dict], query: str, house: str | None, volume: int | None) -> list[dict]:
    """Postacie, które spełniają wszystkie filtry, alfabetycznie."""
    text = normalize(query)
    found = [
        person
        for person in characters
        if text in normalize(person["name"])
        and (house is None or person["house"] == house)
        and (volume is None or volume in person["volumes"])
    ]
    return sorted(found, key=lambda person: sort_key_pl(person["name"]))


def list_row(person: dict) -> PickRow:
    return PickRow(person["id"], person["name"], affiliation(person), person["initials"], *circle_colors(person))


def volume_book(volume: int) -> None:
    """Filtr tomu jako otwarta książka, taka jak na półce. Kliknięcie ją zamyka."""
    title = next(v["short_title"] for v in load_volumes()[0] if v["id"] == volume)
    with st.container(key="ch_volume"):
        image = quote(BOOK_SVG.format(cover=get_house().dd, card=COMMON["card"]))
        name = escape(title).replace(" ", "<br>", 1)
        st.html(
            f"""<div class="book" aria-hidden="true" style="background-image: url('data:image/svg+xml,{image}')">
            <div class="page"><span>Tom</span><span class="number">{volume}</span></div>
            <div class="page"><span class="name">{name}</span></div>
            <span class="close">{icon("close", 14)}</span></div>"""
        )
        st.button(f"Zamknij tom {title}", key="ch_close_volume", on_click=clear_volume)


def top_row(house: str | None, volume: int | None) -> None:
    with st.container(key="ch_top", horizontal=True):
        if volume is None:
            page_header("Postacie", "Wybierz osobę, żeby zobaczyć jej relacje i kartę")
        else:
            page_header("Postacie", "Postacie z wybranego tomu")
            volume_book(volume)
        with st.container(key="ch_filters", width="content"):
            options = [Pill(None, "Wszystkie domy"), *(Pill(h.key, h.name, h.key) for h in HOUSES.values())]
            filter_pills("ch_house", options, house, choose_house, align="right")


def main() -> None:
    characters, _ = load_characters()
    relations, _ = load_relations()
    by_id = {person["id"]: person for person in characters}
    state = st.session_state
    house, volume = state["character_house_filter"], state["volume"]

    st.html(f"<style>{CSS}</style>")
    top_row(house, volume)
    with st.container(key="ch_layout"):
        with st.container(key="ch_side"):
            query = st.text_input(
                "Szukaj postaci",
                key="ch_search",
                placeholder="Szukaj postaci",
                label_visibility="collapsed",
                live=True,
            )
            if found := matching(characters, query, house, volume):
                pick_list(
                    [list_row(person) for person in found],
                    state["character_id"],
                    key="ch_list",
                    label="Postacie",
                    height="var(--ch-list-height)",
                    on_pick=choose_character,
                )
            else:
                empty_state("ch_none", "Nikt nie pasuje do filtrów", "Wyczyść filtry", clear_filters)
        # Wybrana osoba zostaje w sieci i na karcie także wtedy, gdy filtry ukryją ją na liście.
        if person := by_id.get(state["character_id"]):
            with st.container(key="ch_network"):
                st.html("<h2>Sieć relacji</h2>")
                relation_graph(person, by_id, relations, key="ch_graph", on_pick=choose_character)
            character_card(person)


main()

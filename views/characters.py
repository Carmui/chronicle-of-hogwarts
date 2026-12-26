"""Postacie: lista z filtrami, sieć relacji i karta wybranej osoby."""

import streamlit as st

from km.components.character_card import character_card
from km.components.pick_list import PickRow, pick_list
from km.components.relation_graph import affiliation, circle_colors, relation_graph
from km.data import load_characters, load_relations
from km.theme import HOUSES, search_css
from km.ui import Pill, empty_state, filter_pills, normalize, page_header, sort_key_pl, volume_book

# Kolumny układa siatka, bo poniżej 1280 px karta ma stać pod siecią, a lista obok obu.
# Od 1280 px szerokości strona mieści się w oknie o wysokości od 880 px: przewija się tylko lista.
CSS = """
.st-key-ch_top { justify-content: space-between; align-items: flex-start; gap: 16px 24px; min-height: 90px; }
.st-key-ch_filters { gap: 10px; align-items: flex-end; }
.st-key-ch_top { position: relative; }
@media (min-width: 1280px) {
  .st-key-ch_top .st-key-ch_volume { position: absolute; top: -2px; left: 300px; }
}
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
""" + search_css("ch_search")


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


def top_row(house: str | None, volume: int | None) -> None:
    with st.container(key="ch_top", horizontal=True):
        if volume is None:
            page_header("Characters", "Pick someone to see their relationships and card")
        else:
            page_header("Characters", "Characters from the chosen book")
            volume_book("ch", volume, clear_volume)
        with st.container(key="ch_filters", width="content"):
            options = [Pill(None, "All houses"), *(Pill(h.key, h.name, h.key) for h in HOUSES.values())]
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
                "Search characters",
                key="ch_search",
                placeholder="Search characters",
                label_visibility="collapsed",
                live=True,
            )
            if found := matching(characters, query, house, volume):
                pick_list(
                    [list_row(person) for person in found],
                    state["character_id"],
                    key="ch_list",
                    label="Characters",
                    height="var(--ch-list-height)",
                    on_pick=choose_character,
                )
            else:
                empty_state("ch_none", "No one matches the filters", "Clear filters", clear_filters)
        # Wybrana osoba zostaje w sieci i na karcie także wtedy, gdy filtry ukryją ją na liście.
        if person := by_id.get(state["character_id"]):
            with st.container(key="ch_network"):
                st.html("<h2>Relationships</h2>")
                relation_graph(person, by_id, relations, key="ch_graph", on_pick=choose_character)
            character_card(person)


main()

"""Zaklęcia i eliksiry: spis, otwarta księga i szafka z eliksirami."""

import streamlit as st

from km.components.pick_list import PickRow, pick_list
from km.components.potion_shelf import potion_shelf
from km.components.spellbook import potion_html, spell_html, spellbook
from km.data import load_characters, load_potions, load_spells
from km.ui import Pill, empty_state, filter_pills, page_header, sort_key_pl, volume_book

POTION = "potion:"  # przedrostek eliksiru w `spell_id`
CATEGORIES = {
    "defensive": "Defensive",
    "offensive": "Offensive",
    "utility": "Utility",
    "transfiguration": "Transfiguration",
    "unforgivable": "Unforgivable",
}

# Od 1280 px szerokości strona mieści się w oknie o wysokości od 880 px: przewija się tylko spis.
# Nad kolumnami jest 209 px, pod nimi 24 px. `--sp-height` to wysokość kolumn.
CSS = """
.st-key-sp_top { position: relative; justify-content: space-between; align-items: flex-start; gap: 16px 24px; min-height: 85px; }

.st-key-sp_layout { display: grid; grid-template-columns: minmax(0, 1fr); gap: 24px; align-items: start; }
.st-key-sp_layout > *, .st-key-sp_layout > * > * { width: 100% !important; min-width: 0; max-width: none; }
.st-key-sp_side { gap: 10px; --sp-list-height: 260px; }
.st-key-sp_book { --sp-book-height: 580px; }
.st-key-sp_shelf { --sp-shelf-height: 162px; }

@media (min-width: 1280px) and (max-width: 1535.98px) {
  /* Książka stoi między tytułem a pigułkami. */
  .st-key-sp_top .st-key-sp_volume { position: absolute; top: -2px; left: 412px; }
  /* Węższe pigułki, żeby cały rząd zmieścił się obok książki. */
  .st-key-sp_filters button { padding-inline: 10px; }
  .st-key-sp_filters > * > * { gap: 5px; }
}
@media (min-width: 1280px) {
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
  .st-key-sp_top .st-key-sp_volume { position: absolute; top: -2px; left: 450px; }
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


def top_row(spells: list[dict], category: str | None, volume: int | None) -> None:
    with st.container(key="sp_top", horizontal=True):
        hint = "Turn the pages of the book or pick a vial from the shelf" if volume is None else "Spells from the chosen book"
        page_header("Spells & Potions", hint)
        if volume is not None:
            volume_book("sp", volume, clear_volume)
        with st.container(key="sp_filters", width="content"):
            used = {spell["category"] for spell in spells}
            options = [Pill(None, "All"), *(Pill(key, label) for key, label in CATEGORIES.items() if key in used)]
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
            st.html("<h2>Spell index</h2>")
            if found:
                pick_list(
                    [PickRow(spell["id"], spell["name"], spell["effect_short"]) for spell in found],
                    None if potion else opened,
                    key="sp_list",
                    label="Spell index",
                    height="var(--sp-list-height)",
                    on_pick=open_item,
                )
            else:
                empty_state("sp_none", "No spell matches the filters", "Clear filters", clear_filters)
        if potion:
            html = potion_html(potion, potions)
        else:
            spell = next(spell for spell in spells if spell["id"] == opened)
            html = spell_html(spell, meta, {person["id"]: person for person in characters}, found)
        person_id = spellbook(html, key="sp_book", on_turn=open_potion if potion else open_item)
        # Przy wybranym tomie przygasają eliksiry, których w nim nie ma, ale nadal można je otworzyć.
        dimmed = [p["id"] for p in potions if volume is not None and volume not in p["volumes"]]
        potion_shelf(potions, potion["id"] if potion else None, dimmed, key="sp_shelf", on_pick=open_potion)
    if person_id:
        state["character_id"] = person_id
        st.switch_page("views/characters.py", query_params={"house": state["house"]})


main()

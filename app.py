"""Chronicle of Hogwarts: stan domyślny, motyw, nagłówek i nawigacja."""

from pathlib import Path

import streamlit as st

from km import ui
from km.data import DataError
from km.theme import DEFAULT_HOUSE, HOUSES, get_house, inject_css, set_house

APP_NAME = "Chronicle of Hogwarts"
ICON = Path(__file__).parent / "static" / "icons" / "moon.svg"


def init_state() -> None:
    """Ustawia brakujące klucze wspólne (spec/zasady.md §7)."""
    state = st.session_state
    if "house" not in state:
        # `?house=` czytamy tylko przy wejściu. Później motyw zmienia set_house().
        requested = st.query_params.get("house")
        state["house"] = requested if requested in HOUSES else DEFAULT_HOUSE
    state.setdefault("volume", None)
    state.setdefault("character_id", "hermione-granger")
    state.setdefault("character_house_filter", None)
    state.setdefault("spell_id", "expecto-patronum")
    state.setdefault("place_id", None)
    state.setdefault("quiz", {"answers": {}, "step": 0, "done": False})


def header(pages: list, current) -> None:
    query = {"house": st.session_state["house"]}
    with st.container(key="km_header", horizontal=True, vertical_alignment="center"):
        with st.container(key="km_logo", horizontal=True, vertical_alignment="center"):
            st.page_link(pages[0], label=APP_NAME, query_params=query)
        with st.container(key="km_menu", horizontal=True, vertical_alignment="center"):
            for number, page in enumerate(pages):
                with st.container(key="km_nav_active" if page is current else f"km_nav_{number}"):
                    st.page_link(page, query_params=query)
        with st.container(key="km_theme", horizontal=True, vertical_alignment="center"):
            st.html(
                f'<span class="km-theme-name">Theme: <strong>{get_house().name}</strong></span>',
                width="content",
            )
            for key, house in HOUSES.items():
                st.button(
                    house.name,
                    key=f"km_house_{key}",
                    type="primary" if key == st.session_state["house"] else "secondary",
                    on_click=set_house,
                    args=(key,),
                )


pages = [
    st.Page("views/home.py", title="Home", default=True),
    st.Page("views/characters.py", title="Characters", url_path="characters"),
    st.Page("views/spells.py", title="Spells & Potions", url_path="spells"),
    st.Page("views/map.py", title="Map of Places", url_path="map"),
    st.Page("views/quiz.py", title="Sorting Hat", url_path="sorting-hat"),
]
page = st.navigation(pages, position="hidden")
st.set_page_config(
    page_title=f"{page.title} · {APP_NAME}", page_icon=str(ICON), layout="wide"
)

init_state()
inject_css()
header(pages, page)
content = st.container(key="km_page")
# Przed treścią strony, bo st.stop() na stronie kończy też ten skrypt.
ui.sync_aria(page.url_path)
with content:
    try:
        page.run()
    except DataError as error:
        st.error(str(error))

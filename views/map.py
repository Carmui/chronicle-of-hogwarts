"""Mapa miejsc: plany filmowe na pergaminie, trasa zwiedzania i panel ze zdjęciem."""

from html import escape

import streamlit as st

from km.components.mini_map import route_places
from km.components.parchment_map import parchment_map
from km.data import FILMS, load_geo, load_places
from km.ui import Pill, filter_pills, page_header

# Strona zajmuje całe okno pod nagłówkiem (76 px) i mieści się w nim od 880 px wysokości.
# Mapa dochodzi do krawędzi okna, dlatego układ cofa marginesy strony.
CSS = """
.st-key-ma_layout {
  --ma-height: max(804px, calc(100vh - 76px)); display: grid; gap: 0;
  grid-template-columns: minmax(0, 1fr) 420px; width: calc(100% + 2 * var(--km-gutter)); max-width: none;
  margin: calc(-1 * var(--km-page-top)) calc(-1 * var(--km-gutter)) calc(-1 * var(--km-gutter));
}
.st-key-ma_layout > *, .st-key-ma_layout > * > * { width: 100% !important; min-width: 0; max-width: none; }

.st-key-ma_sea {
  position: relative; flex: none; gap: 0; height: var(--ma-height); --ma-map-height: var(--ma-height);
  /* Poniżej 1280 px ląd mieści się między tytułem a filtrem, a obok niego jest miejsce na etykiety. */
  --ma-land-x: 20%; --ma-land-bottom: 24px;
  --ma-land-width: min(88cqw, calc((100cqh - 150px - var(--ma-land-bottom)) * 470 / 520));
}
.st-key-ma_sea:has(.st-key-ma_films) { --ma-land-bottom: 130px; }
.st-key-ma_sea > :has(> .st-key-ma_title), .st-key-ma_sea > :has(> .st-key-ma_films) {
  position: absolute; z-index: 1; left: var(--km-gutter); width: 310px !important; max-width: calc(100% - 2 * var(--km-gutter));
}
.st-key-ma_sea > :has(> .st-key-ma_title) { top: var(--km-page-top); }
.st-key-ma_sea > :has(> .st-key-ma_films) { bottom: 24px; }
.st-key-ma_title h1 { white-space: nowrap; }
.st-key-ma_films { gap: 10px; }
.st-key-ma_films .caption { margin: 0; font-size: 15px; font-weight: 600; }
.st-key-ma_films button { min-width: 38px; padding: 6px 14px; }

/* Ciemny panel do krawędzi okna, jak przy mini mapie na Stronie głównej. */
.st-key-ma_panel {
  flex: none; height: var(--ma-height); padding: 22px 28px; color: var(--km-on-dark);
  background: linear-gradient(var(--km-d), var(--km-dd)); --ma-photo: 16 / 10;
}
.st-key-ma_panel figure { margin: 0 0 12px; }
.st-key-ma_panel .print { padding: 9px; border-radius: 4px; background: var(--km-card); box-shadow: 0 6px 14px rgb(0 0 0 / .35); }
.st-key-ma_panel img { display: block; width: 100%; aspect-ratio: var(--ma-photo); object-fit: cover; }
.st-key-ma_panel figcaption { margin-top: 8px; font-size: 12.5px; line-height: 1.5; }
.st-key-ma_panel a { color: var(--km-on-dark); text-decoration: underline; text-underline-offset: 2px; }
.st-key-ma_panel a:focus-visible { outline-color: var(--km-on-dark) !important; }
.st-key-ma_panel p { margin: 0; font-size: 16px; line-height: 24px; }
.st-key-ma_panel .role { font-size: 15px; font-weight: 500; line-height: 20px; }
.st-key-ma_panel :is(h2, h3) { color: var(--km-on-dark); }
.st-key-ma_panel h2 { font-size: 30px; }
.st-key-ma_panel h3 { margin: 12px 0 4px; font-size: 19px; }

@media (min-width: 1280px) {
  /* Ląd wypełnia wysokość. W wysokim oknie ogranicza go tytuł: opis kończy się przed 312 px,
     a Hebrydy zaczynają się w 28,5% szerokości pola mapy. */
  .st-key-ma_sea.st-key-ma_sea {
    --ma-land-x: 100%; --ma-land-bottom: 0px; --ma-land-limit: calc((100cqw - 312px) / .715);
    --ma-land-width: min(100cqw, var(--ma-land-limit), calc(100cqh * 470 / 520));
  }
}
@media (min-width: 1536px) {
  .st-key-ma_layout { grid-template-columns: minmax(0, 1fr) 520px; }
  .st-key-ma_panel { padding: 28px 32px; --ma-photo: 3 / 2; }
  .st-key-ma_sea.st-key-ma_sea { --ma-land-x: 58%; --ma-land-limit: calc((58cqw - 312px) / .295); }
}
@media (max-width: 899.98px) {
  .st-key-ma_layout { grid-template-columns: minmax(0, 1fr); }
  .st-key-ma_sea { --ma-height: calc(min(88vw, 560px) * 520 / 470 + 150px + var(--ma-land-bottom)); }
  .st-key-ma_panel { height: auto; padding: 24px var(--km-gutter); }
}
"""


# --- Obliczenia ---------------------------------------------------------------


def film_options(places: list[dict]) -> list[str]:
    """Części filmu, które mają na mapie choć jedno miejsce."""
    return [film for film in FILMS if any(film in place["films"] for place in places)]


# --- Zmiany stanu -------------------------------------------------------------


def pick_place(place_id: str) -> None:
    st.session_state["place_id"] = place_id


def choose_film(film: str | None) -> None:
    st.session_state["ma_film"] = film


# --- Elementy -----------------------------------------------------------------


def sea(places: list[dict], selected: str) -> None:
    """Mapa z tytułem i filtrem części filmu."""
    films = film_options(places)
    film = st.session_state.get("ma_film")
    if film not in films:
        film = None
    with st.container(key="ma_sea"):
        with st.container(key="ma_title"):
            page_header("Map of Places", "Film locations and the route linking them")
        parchment_map(load_geo()[0], places, selected, film, key="ma_map", on_pick=pick_place)
        if films:
            with st.container(key="ma_films"):
                st.html('<p class="caption">Film</p>')
                options = [Pill(None, "All"), *(Pill(value, value) for value in films)]
                filter_pills("ma_film", options, film, choose_film)


def photo_html(place: dict) -> str:
    """Zdjęcie jak odbitka. Podpis z autorem i licencją jest warunkiem jego użycia."""
    if place["photo"] is None:
        return ""
    author, licence = (
        f'<a href="{escape(place[url])}" target="_blank" rel="noopener">{escape(place[text])}</a>'
        for text, url in (("photo_author", "photo_url"), ("photo_license", "photo_license_url"))
    )
    return (
        f'<figure><div class="print"><img src="app/static/places/{place["photo"]}" alt="{escape(place["photo_alt"])}"></div>'
        f"<figcaption>Photo: {author}, Wikimedia Commons, {licence}</figcaption></figure>"
    )


def place_panel(place: dict) -> None:
    texts = "".join(
        f"<h3>{title}</h3><p>{escape(place[field])}</p>"
        for title, field in (("In the film", "in_film"), ("On site", "on_site"))
        if place[field]
    )
    role = place["role"][0].upper() + place["role"][1:]
    with st.container(key="ma_panel"):
        st.html(f'{photo_html(place)}<p class="role">{escape(role)}</p><h2>{escape(place["name"])}</h2>{texts}')


def main() -> None:
    places, _ = load_places()
    chosen = st.session_state["place_id"]
    # Bez wyboru otwarty jest pierwszy przystanek trasy.
    place = next((p for p in places if p["id"] == chosen), (route_places(places) or places)[0])

    st.html(f"<style>{CSS}</style>")
    with st.container(key="ma_layout"):
        sea(places, place["id"])
        place_panel(place)


main()

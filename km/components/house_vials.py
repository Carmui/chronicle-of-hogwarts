"""Punkty domów jako cztery probówki z płynem (komponent v2, SVG)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import streamlit as st

from km.theme import COMMON, HOUSES
from km.ui import COMPONENT_CSS

FULL = 500  # punkty w pełnej probówce
WIDTH, HEIGHT = 58, 190
WALL = 3  # odstęp płynu od krawędzi szkła
RIM = 8  # wysokość kołnierza nad wnętrzem
INNER = HEIGHT - RIM - WALL  # wysokość wnętrza


def vials(houses: Sequence[Mapping]) -> list[dict]:
    """Dane probówek od największej liczby punktów. `level` to wysokość płynu w px."""
    return [
        {
            "name": HOUSES[house["id"]].name,
            "points": house["points"],
            "color": HOUSES[house["id"]].c,
            "level": round(INNER * min(house["points"] / FULL, 1), 2),
        }
        for house in sorted(houses, key=lambda house: -house["points"])
    ]


def summary(items: Sequence[Mapping]) -> str:
    """Tekst dla czytników ekranu."""
    return "Punkty domów: " + ", ".join(f"{item['name']} {item['points']}" for item in items)


_HTML = '<div class="vials" role="img"></div>'

_CSS = COMPONENT_CSS + """
.vials { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; }
.vial { display: flex; flex-direction: column; align-items: center; color: var(--km-ink); }
.points { margin-bottom: 8px; font-size: 17px; font-weight: 600; }
.name { margin-top: 10px; font-size: 15px; }
/* Strona może zmniejszyć probówki, proporcje płynu zostają. */
svg { display: block; width: auto; height: var(--ho-vial-height, 190px); }
"""

_BODY_R = WIDTH / 2 - 4  # promień dna szkła
_LIQUID_R = _BODY_R - WALL

_JS = f"""
const [WIDTH, HEIGHT, RIM, WALL, BODY_R, LIQUID_R] = [{WIDTH}, {HEIGHT}, {RIM}, {WALL}, {_BODY_R}, {_LIQUID_R}];
const [GLASS, OUTLINE] = ['{COMMON["bg"]}', '{COMMON["neutral"]}'];
""" + """
const tube = (radius, bottom) => {
  const [left, right] = [WIDTH / 2 - radius, WIDTH / 2 + radius];
  return `M${left} ${RIM}V${bottom - radius}A${radius} ${radius} 0 0 0 ${right} ${bottom - radius}V${RIM}Z`;
};

const buildVial = (item, i) => {
  const vial = document.createElement('div');
  vial.className = 'vial';
  vial.innerHTML = `
    <span class="points"></span>
    <svg width="${WIDTH}" height="${HEIGHT}" viewBox="0 0 ${WIDTH} ${HEIGHT}">
      <clipPath id="inside-${i}"><path d="${tube(LIQUID_R, HEIGHT - WALL)}"/></clipPath>
      <path d="${tube(BODY_R, HEIGHT - 1)}" fill="${GLASS}" stroke="${OUTLINE}" stroke-width="1.5"/>
      <rect class="liquid" clip-path="url(#inside-${i})" x="0" width="${WIDTH}"
        y="${HEIGHT - WALL - item.level}" height="${item.level}" fill="${item.color}"/>
      <rect x="1" y="1" width="${WIDTH - 2}" height="${RIM - 1}" rx="3" fill="${GLASS}" stroke="${OUTLINE}" stroke-width="1.5"/>
    </svg>
    <span class="name"></span>`;
  vial.querySelector('.points').textContent = item.points;
  vial.querySelector('.name').textContent = item.name;
  return vial;
};

export default function ({ data, parentElement }) {
  const group = parentElement.querySelector('.vials');
  group.setAttribute('aria-label', data.label);
  group.replaceChildren(...data.vials.map(buildVial));
}
"""

_component = st.components.v2.component("km_house_vials", html=_HTML, css=_CSS, js=_JS)


def house_vials(houses: Sequence[Mapping], *, key: str) -> None:
    """Rysuje probówki domów (rekordy z `load_houses()`)."""
    items = vials(houses)
    _component(key=key, data={"vials": items, "label": summary(items)})

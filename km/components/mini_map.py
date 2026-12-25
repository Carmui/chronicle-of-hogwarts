"""Mini mapa trasy domyślnej i lista jej miejsc (komponent v2)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from itertools import product

import streamlit as st

from km.geo import BOX, project
from km.ui import COMPONENT_CSS

MAX_WIDTH = 430
# Szerokości mapy, przy których sprawdzamy etykiety: małe okno, 1280 px i 1600 px.
WIDTHS = (320, 356, MAX_WIDTH)
POINT = 20  # pole kliknięcia punktu
LABEL_H = 16
LABEL_GAP = 10  # od środka punktu do etykiety
SHIFTS = (0, -6, 6, -10, 10, -14, 14)

Box = tuple[float, float, float, float]


def route_places(places: Sequence[Mapping]) -> list[Mapping]:
    """Miejsca trasy domyślnej w jej kolejności."""
    return sorted((p for p in places if p["route_order"] is not None), key=lambda p: p["route_order"])


# --- Etykiety -----------------------------------------------------------------


def label_width(text: str) -> float:
    """Szerokość etykiety 12,5 px z zapasem. Test porównuje ją z przeglądarką."""
    return sum(12 if char in "MWmw" else 7.8 for char in text)


def label_box(place: Mapping, side: str, dy: int, width: float) -> Box:
    """Prostokąt etykiety (lewo, góra, prawo, dół) na mapie o podanej szerokości."""
    x, y = (value * width / BOX[0] for value in project(place["lat"], place["lon"]))
    left = x + LABEL_GAP if side == "right" else x - LABEL_GAP - label_width(place["name"])
    top = y + dy - LABEL_H / 2
    return left, top, left + label_width(place["name"]), top + LABEL_H


def point_box(place: Mapping, width: float) -> Box:
    x, y = (value * width / BOX[0] for value in project(place["lat"], place["lon"]))
    return x - 6, y - 6, x + 6, y + 6


def route_boxes(places: Sequence[Mapping], width: float) -> list[Box]:
    """Małe prostokąty wzdłuż linii trasy, co jedną dwudziestą odcinka."""
    points = [project(place["lat"], place["lon"]) for place in route_places(places)]
    boxes = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        for step in range(1, 20):
            x = (x1 + (x2 - x1) * step / 20) * width / BOX[0]
            y = (y1 + (y2 - y1) * step / 20) * width / BOX[0]
            boxes.append((x - 1, y - 1, x + 1, y + 1))
    return boxes


def overlap(a: Box, b: Box) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def place_labels(places: Sequence[Mapping]) -> dict[str, tuple[str, int]]:
    """Strona i przesunięcie etykiety każdego miejsca, bez kolizji przy `WIDTHS`.

    Wartości `label_side` i `label_dy` z danych mają pierwszeństwo. Inne są
    używane tylko wtedy, gdy etykieta nachodziłaby na punkt, linię trasy albo inną
    etykietę.
    """
    taken = {width: [*(point_box(p, width) for p in places), *route_boxes(places, width)] for width in WIDTHS}

    def fits(place: Mapping, option: tuple[str, int]) -> bool:
        for width in WIDTHS:
            box = label_box(place, *option, width)
            if any(overlap(box, other) for other in taken[width]):
                return False
        return True

    def options(place: Mapping) -> list[tuple[str, int]]:
        own, other = place["label_side"], "left" if place["label_side"] == "right" else "right"
        return [(own, place["label_dy"]), *product((own, other), SHIFTS)]

    # Najpierw miejsca, które mają najmniej wolnych ustawień.
    crowded = sorted(places, key=lambda place: sum(fits(place, option) for option in options(place)))
    result = {}
    for place in crowded:
        chosen = next((option for option in options(place) if fits(place, option)), options(place)[0])
        for width in WIDTHS:
            taken[width].append(label_box(place, *chosen, width))
        result[place["id"]] = chosen
    return result


# --- Komponent ----------------------------------------------------------------

_HTML = """
<div class="wrap">
  <div class="layout">
    <div class="map" role="group" aria-label="Mapa planów filmowych"><svg aria-hidden="true"></svg></div>
    <div class="list" role="group" aria-label="Lista planów filmowych"></div>
  </div>
</div>
"""

_CSS = COMPONENT_CSS + f"""
.wrap {{ container-type: inline-size; color: var(--km-on-dark); }}
button {{ border: 0; background: none; color: inherit; }}
.wrap button:focus-visible {{ outline-color: var(--km-on-dark); }}
.layout {{ display: grid; gap: 12px 40px; }}
.map {{ position: relative; width: 100%; max-width: var(--ho-map-width, {MAX_WIDTH}px); margin: 0 auto; aspect-ratio: {BOX[0]} / {BOX[1]}; }}
svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.land {{
  fill: var(--km-on-dark); fill-opacity: .12; stroke: var(--km-on-dark); stroke-opacity: .25;
  vector-effect: non-scaling-stroke;
}}
.route {{
  fill: none; stroke: var(--km-a); stroke-width: 2.5px; stroke-dasharray: 0 7; stroke-linecap: round;
  stroke-linejoin: round; vector-effect: non-scaling-stroke;
}}
.point {{
  position: absolute; width: {POINT}px; height: {POINT}px; margin: -{POINT / 2}px; padding: 0; border-radius: 50%;
}}
.point::before {{
  content: ""; position: absolute; inset: 5px; border-radius: 50%; background: var(--km-a);
  box-shadow: 0 0 9px 3px color-mix(in srgb, var(--km-a) 45%, transparent);
}}
.label {{
  position: absolute; height: {LABEL_H}px; line-height: {LABEL_H}px; margin-top: -{LABEL_H / 2}px;
  font-size: 12.5px; white-space: nowrap;
}}
.label.right {{ left: {POINT / 2 + LABEL_GAP}px; }}
.label.left {{ right: {POINT / 2 + LABEL_GAP}px; }}
.row {{
  display: flex; justify-content: space-between; gap: 16px; width: 100%; padding: var(--ho-row-padding, 8px) 4px; line-height: 20px; text-align: left;
  border-top: 1px solid color-mix(in srgb, var(--km-on-dark) 15%, transparent);
}}
.row:first-child {{ border-top: 0; }}
.row:hover {{ background: color-mix(in srgb, var(--km-on-dark) 8%, transparent); }}
.row strong {{ font-weight: 600; }}
.row span {{ text-align: right; }}
/* Panel pod treścią jest szeroki, więc lista staje obok mapy. */
@container (min-width: 720px) {{
  .layout {{ grid-template-columns: {MAX_WIDTH}px minmax(0, 1fr); align-items: center; }}
}}
"""

_JS = """
const makePath = (className, d) => {
  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  path.setAttribute('class', className);
  path.setAttribute('d', d);
  return path;
};
const makeButton = (className, place) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = className;
  button.dataset.id = place.id;
  button.setAttribute('aria-label', `${place.name}, ${place.role}`);
  return button;
};
const makeText = (tag, className, text) => {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text;
  return element;
};

export default function ({ data, parentElement, setTriggerValue }) {
  const [map, svg, list] = ['.map', 'svg', '.list'].map((selector) => parentElement.querySelector(selector));
  const [width, height] = data.box;
  svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
  svg.replaceChildren(...data.land.map((d) => makePath('land', d)), makePath('route', data.route));

  map.replaceChildren(svg, ...data.places.map((place) => {
    const button = makeButton('point', place);
    button.style.left = `${100 * place.x / width}%`;
    button.style.top = `${100 * place.y / height}%`;
    const label = makeText('span', `label ${place.side}`, place.name);
    label.style.top = `calc(50% + ${place.dy}px)`;
    button.append(label);
    return button;
  }));
  list.replaceChildren(...data.places.map((place) => {
    const button = makeButton('row', place);
    button.append(makeText('strong', '', place.name), makeText('span', '', place.role));
    return button;
  }));

  parentElement.querySelector('.layout').onclick = (event) => {
    const button = event.target.closest('button');
    if (button) setTriggerValue('picked', button.dataset.id);
  };
}
"""

_component = st.components.v2.component("km_mini_map", html=_HTML, css=_CSS, js=_JS)


def map_data(land: Sequence[str], places: Sequence[Mapping]) -> dict:
    """Współrzędne i teksty dla komponentu. Miejsca są od północy, a linia w kolejności trasy."""
    route = route_places(places)
    points = {place["id"]: project(place["lat"], place["lon"]) for place in route}
    from_north = sorted(route, key=lambda place: -place["lat"])
    labels = place_labels(from_north)
    return {
        "box": BOX,
        "land": land,
        "route": "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points.values()) if points else "",
        "places": [
            {
                "id": place["id"],
                "name": place["name"],
                "role": place["role"],
                "x": round(points[place["id"]][0], 1),
                "y": round(points[place["id"]][1], 1),
                "side": labels[place["id"]][0],
                "dy": labels[place["id"]][1],
            }
            for place in from_north
        ],
    }


def mini_map(land: Sequence[str], places: Sequence[Mapping], *, key: str) -> str | None:
    """Rysuje mapę i listę. Zwraca `id` miejsca tylko w przebiegu po kliknięciu."""
    result = _component(key=key, data=map_data(land, places), on_picked_change=lambda: None)
    return result.picked if result.picked in {place["id"] for place in places} else None

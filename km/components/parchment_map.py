"""Pergaminowa mapa miejsc ze śladami stóp wzdłuż trasy (komponent v2)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

import streamlit as st

from km.components.mini_map import route_places
from km.geo import BOX, project
from km.ui import COMPONENT_CSS

POINT = 26
HALO = 56
LABEL_H = 20
# Od środka punktu do etykiety: zwykłej i odsuniętej za poświatę.
LABEL_GAP, SELECTED_GAP = 19, 34

Box = tuple[float, float, float, float]


# --- Etykiety w pikselach, do testu kolizji -------------------------------------


def label_width(text: str) -> float:
    """Szerokość etykiety 16 px z zapasem. Test porównuje ją z przeglądarką."""
    return sum(15 if char in "MWmw" else 9.8 for char in text)


def label_box(place: Mapping, scale: float, selected: bool = False) -> Box:
    """Prostokąt etykiety (lewo, góra, prawo, dół). `scale` to piksele na jednostkę mapy."""
    x, y = (value * scale for value in project(place["lat"], place["lon"]))
    gap, width = SELECTED_GAP if selected else LABEL_GAP, label_width(place["name"])
    left = x + gap if place["label_side"] == "right" else x - gap - width
    top = y + place["label_dy"] - LABEL_H / 2
    return left, top, left + width, top + LABEL_H


def point_box(place: Mapping, scale: float) -> Box:
    x, y = (value * scale for value in project(place["lat"], place["lon"]))
    return x - POINT / 2, y - POINT / 2, x + POINT / 2, y + POINT / 2


# --- Komponent ----------------------------------------------------------------

_HTML = """
<div class="map" role="group" aria-label="Mapa planów filmowych">
  <p class="km-sr"></p>
  <div class="land-box">
    <svg class="land" aria-hidden="true"></svg>
    <div class="halo" hidden></div>
    <svg class="feet" aria-hidden="true"></svg>
  </div>
</div>
"""

# Strona ustawia: --ma-map-height, --ma-land-width, --ma-land-x (0% z lewej, 100% z prawej)
# i --ma-land-bottom. Punkty stoją w procentach pola mapy, więc skalują się razem z lądem.
_CSS = COMPONENT_CSS + f"""
.map {{
  position: relative; overflow: hidden; height: var(--ma-map-height, 804px); container-type: size;
  background: radial-gradient(ellipse at 58% 48%, #EFE3C6, #E3D3AC);
}}
.map::after {{
  content: ""; position: absolute; inset: 0; pointer-events: none;
  box-shadow: inset -14px 0 14px -10px rgb(43 38 34 / .25);
}}
@media (max-width: 899.98px) {{ .map::after {{ content: none; }} }}
.land-box {{
  position: absolute; left: var(--ma-land-x, 58%); transform: translateX(calc(-1 * var(--ma-land-x, 58%)));
  bottom: var(--ma-land-bottom, 0px); width: var(--ma-land-width, 100cqw); aspect-ratio: {BOX[0]} / {BOX[1]};
}}
svg {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }}
.land path {{ fill: #FBF5E3; stroke: #A58E5C; stroke-width: 1.2px; vector-effect: non-scaling-stroke; }}
.feet {{ fill: var(--km-t); }}
.halo {{
  position: absolute; width: {HALO}px; height: {HALO}px; margin: -{HALO / 2}px; border-radius: 50%;
  background: var(--km-t); opacity: .25;
}}
.point {{
  position: absolute; width: {POINT}px; height: {POINT}px; margin: -{POINT / 2}px; padding: 0;
  border: 0; border-radius: 50%; background: none;
}}
.dot {{
  display: flex; align-items: center; justify-content: center; width: 100%; height: 100%; border-radius: 50%;
  border: 2.5px solid var(--km-dd); background: var(--km-card); color: #FFFFFF; font-size: 14px; font-weight: 600;
}}
.on .dot {{ background: var(--km-dd); }}
.label {{
  position: absolute; height: {LABEL_H}px; margin-top: -{LABEL_H / 2}px; line-height: {LABEL_H}px;
  font-size: 16px; font-weight: 600; white-space: nowrap; color: var(--km-ink);
  -webkit-text-stroke: 4px #FBF5E3; paint-order: stroke fill;
}}
.right .label {{ left: {POINT / 2 + LABEL_GAP}px; }}
.left .label {{ right: {POINT / 2 + LABEL_GAP}px; }}
.right[aria-pressed="true"] .label {{ left: {POINT / 2 + SELECTED_GAP}px; }}
.left[aria-pressed="true"] .label {{ right: {POINT / 2 + SELECTED_GAP}px; }}
.dim > * {{ opacity: .3; }}
"""

_JS = """
const RADIUS = 13;   // koło punktu
const FOOT = 5.5;    // połowa długości śladu
const STEP = 15;     // odstęp śladów wzdłuż trasy
const SIDE = 4;      // odsunięcie śladu od linii

const svgElement = (tag, attributes) => {
  const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
  Object.entries(attributes).forEach(([name, value]) => element.setAttribute(name, value));
  return element;
};

const foot = ({ x, y, angle }) => {
  const group = svgElement('g', { transform: `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${angle.toFixed(1)})` });
  group.append(
    svgElement('ellipse', { cx: 2.1, rx: 3.4, ry: 2.5 }),
    svgElement('ellipse', { cx: -4, rx: 1.5, ry: 1.7 }),
  );
  return group;
};

// Ślady od punktu a do b. Omijają koła wszystkich punktów, a między bliskimi zostaje jeden.
const walk = (a, b, points) => {
  const [dx, dy] = [b.x - a.x, b.y - a.y];
  const length = Math.hypot(dx, dy);
  if (!length) return [];
  const margin = RADIUS + 2 + FOOT;
  const free = length - 2 * margin;
  const count = Math.max(1, Math.round(free / STEP) + 1);
  const all = Array.from({ length: count }, (_, i) => {
    const along = count === 1 ? length / 2 : margin + (free * i) / (count - 1);
    const side = i % 2 ? SIDE : -SIDE;
    return {
      x: a.x + (dx * along - dy * side) / length,
      y: a.y + (dy * along + dx * side) / length,
      angle: (Math.atan2(dy, dx) * 180) / Math.PI,
    };
  });
  const others = points.filter((p) => p !== a && p !== b);
  const visible = all.filter((f) => others.every((p) => Math.hypot(p.x - f.x, p.y - f.y) > RADIUS + FOOT));
  return visible.length ? visible : [all[Math.floor(count / 2)]];
};

const makePoint = (id) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.dataset.id = id;
  const [dot, label] = ['dot', 'label'].map((name) => {
    const element = document.createElement('span');
    element.className = name;
    return element;
  });
  button.append(dot, label);
  return button;
};

export default function ({ data, parentElement, setTriggerValue }) {
  const find = (selector) => parentElement.querySelector(selector);
  const [box, land, halo, feet] = ['.land-box', '.land', '.halo', '.feet'].map(find);
  const [width, height] = data.box;
  const place = (element, { x, y }) => {
    element.style.left = `${(100 * x) / width}%`;
    element.style.top = `${(100 * y) / height}%`;
  };

  find('.km-sr').textContent = data.summary;
  if (!land.childElementCount) {
    land.setAttribute('viewBox', `0 0 ${width} ${height}`);
    land.append(...data.land.map((d) => svgElement('path', { d })));
  }

  // Przyciski zostają te same między przebiegami, żeby nie gubić fokusu.
  const old = new Map([...box.querySelectorAll('.point')].map((button) => [button.dataset.id, button]));
  data.places.forEach((item) => {
    const button = old.get(item.id) ?? box.appendChild(makePoint(item.id));
    old.delete(item.id);
    button.className = `point ${item.side}${item.stop ? ' on' : ''}${item.dim ? ' dim' : ''}`;
    button.setAttribute('aria-label', `${item.name}, ${item.role}`);
    button.setAttribute('aria-pressed', String(item.id === data.selected));
    place(button, item);
    button.querySelector('.dot').textContent = item.stop ?? '';
    const label = button.querySelector('.label');
    label.textContent = item.name;
    label.style.top = `calc(50% + ${item.dy}px)`;
  });
  old.forEach((button) => button.remove());

  const selected = data.places.find((item) => item.id === data.selected);
  halo.hidden = !selected;
  if (selected) place(halo, selected);

  // Ślady mają stałą wielkość w pikselach, więc po zmianie rozmiaru mapy układamy je od nowa.
  box.kmDraw = () => {
    const scale = box.clientWidth / width;
    if (!scale) return;
    const points = data.places.map((item) => ({ stop: item.stop, x: item.x * scale, y: item.y * scale }));
    const route = points.filter((point) => point.stop).sort((a, b) => a.stop - b.stop);
    feet.replaceChildren(...route.slice(1).flatMap((point, i) => walk(route[i], point, points)).map(foot));
  };
  box.kmDraw();
  if (!box.kmObserver) {
    box.kmObserver = new ResizeObserver(() => box.kmDraw());
    box.kmObserver.observe(box);
  }

  box.onclick = (event) => {
    const button = event.target.closest('button');
    if (button) setTriggerValue('picked', button.dataset.id);
  };
}
"""

_component = st.components.v2.component("km_parchment_map", html=_HTML, css=_CSS, js=_JS)


def map_data(land: Sequence[str], places: Sequence[Mapping], selected: str | None, film: str | None) -> dict:
    """Współrzędne, numery przystanków (kolejność `route_order`) i teksty dla komponentu."""
    route = route_places(places)
    stops = {place["id"]: number for number, place in enumerate(route, start=1)}
    summary = f"Trasa zwiedzania: {', '.join(place['name'] for place in route)}."
    if film is not None:
        matching = [place["name"] for place in places if film in place["films"]]
        summary += f" Miejsca z części {film}: {', '.join(matching)}."
    points = []
    for place in places:
        x, y = project(place["lat"], place["lon"])
        points.append(
            {
                "id": place["id"],
                "name": place["name"],
                "role": place["role"],
                "x": round(x, 2),
                "y": round(y, 2),
                "side": place["label_side"],
                "dy": place["label_dy"],
                "stop": stops.get(place["id"]),
                "dim": film is not None and film not in place["films"],
            }
        )
    return {"box": BOX, "land": land, "places": points, "selected": selected, "summary": summary}


def parchment_map(
    land: Sequence[str],
    places: Sequence[Mapping],
    selected: str | None,
    film: str | None,
    *,
    key: str,
    on_pick: Callable[[str], None],
) -> None:
    """Rysuje mapę. Kliknięcie punktu albo etykiety woła `on_pick(id)` przed kolejnym przebiegiem."""
    ids = {place["id"] for place in places}

    def picked() -> None:
        place_id = st.session_state[key].get("picked")
        if place_id in ids:
            on_pick(place_id)

    _component(key=key, data=map_data(land, places, selected, film), on_picked_change=picked)

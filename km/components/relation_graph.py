"""Sieć relacji jednej osoby (komponent v2, SVG i przyciski).

Dobór osób i rozkład liczą czyste funkcje `neighbours()` i `layout()`, a JavaScript
tylko rysuje gotowe współrzędne.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass

import streamlit as st

from km.theme import COMMON, HOUSES
from km.ui import COMPONENT_CSS, icon, plural_pl, sort_key_pl

MAX_NEIGHBOURS = 12
# Znaczek na linii → podpis i ikona. Kolejność obowiązuje w legendzie.
TYPES = {
    "friend": ("przyjaźń", "heart"),
    "family": ("rodzina", "home"),
    "teacher": ("nauczyciel", "book"),
    "conflict": ("konflikt", "close"),
}
# Typ relacji → jego znaczki. Kolejność obowiązuje w grupach na okręgu.
BADGES = {
    "friend": ("friend",),
    "family": ("family",),
    "family_conflict": ("family", "conflict"),
    "teacher": ("teacher",),
    "conflict": ("conflict",),
}
TYPE_ORDER = tuple(BADGES)

CENTER_R = 44
CENTER_RING = 5  # jasna obwódka środkowego koła
NODE_R = 22
BADGE_R = 13  # znaczek typu relacji w połowie linii
BADGE_STEP = 28  # odległość środków dwóch znaczków na jednej linii
LABEL_GAP = 8
LABEL_H = 20
LABEL_MAX = 116  # dłuższa etykieta kończy się wielokropkiem
MARGIN = 4
# Pola rysunku. Przeglądarka bierze największe, które mieści się w kolumnie i w wysokości `--ch-stage-height`.
SIZES = ((720, 560), (600, 500), (560, 470), (520, 440))


# --- Dobór osób ---------------------------------------------------------------


@dataclass(frozen=True)
class Neighbour:
    """Osoba z obwodu i jej relacja z osobą w środku."""

    person: Mapping
    relation: Mapping

    @property
    def type_label(self) -> str:
        """Kim ta osoba jest dla osoby w środku. W relacji `teacher` nauczycielem jest `source_id`."""
        if self.relation["type"] == "teacher" and self.relation["target_id"] == self.person["id"]:
            return "uczeń"
        return " i ".join(TYPES[badge][0] for badge in BADGES[self.relation["type"]])


def neighbours(
    character_id: str, characters: Mapping[str, Mapping], relations: Sequence[Mapping]
) -> tuple[list[Neighbour], int]:
    """Osoby na okrąg w kolejności rozkładu i liczba relacji ukrytych."""
    found = []
    for relation in relations:
        ends = (relation["source_id"], relation["target_id"])
        if character_id in ends:
            other = ends[1] if ends[0] == character_id else ends[0]
            found.append(Neighbour(characters[other], relation))
    by_name = lambda n: (sort_key_pl(n.person["name"]), n.person["id"])  # noqa: E731
    strongest = sorted(found, key=lambda n: (-(n.relation["strength"] or 0), by_name(n)))
    shown = strongest[:MAX_NEIGHBOURS]
    shown.sort(key=lambda n: (TYPE_ORDER.index(n.relation["type"]), by_name(n)))
    return shown, len(found) - len(shown)


def ring_edges(ids: Sequence[str], relations: Sequence[Mapping]) -> list[tuple[int, int]]:
    """Relacje między osobami z obwodu jako pary numerów węzłów."""
    index = {person_id: i for i, person_id in enumerate(ids)}
    return [
        (index[r["source_id"]], index[r["target_id"]])
        for r in relations
        if r["source_id"] in index and r["target_id"] in index
    ]


# --- Rozkład ------------------------------------------------------------------


@dataclass(frozen=True)
class Node:
    x: float
    y: float
    label_x: float  # lewy górny róg etykiety
    label_y: float
    label_w: float
    align: str  # wyrównanie tekstu w polu etykiety


@dataclass(frozen=True)
class Layout:
    width: int
    height: int
    radius: float
    nodes: list[Node]


def label_width(text: str) -> float:
    """Szerokość etykiety 15 px z zapasem. Test porównuje ją z przeglądarką."""
    width = sum(14 if char in "MWmw@" else 5.5 if char in "ijltfrI.' " else 9.5 for char in text)
    return min(width + 4, LABEL_MAX)


def layout(labels: Sequence[str], width: int, height: int) -> Layout:
    """Współrzędne węzłów i etykiet. Te same dane zawsze dają ten sam wynik.

    Pierwszy węzeł stoi na górze, następne zgodnie z ruchem wskazówek zegara.
    Etykieta leży za węzłem, patrząc od środka, więc żadna linia jej nie przecina.
    """
    reach = NODE_R + LABEL_GAP
    half_w, half_h = width / 2 - MARGIN, height / 2 - MARGIN
    placed = []
    limits = [half_h - reach - LABEL_H]
    for i, text in enumerate(labels):
        angle = 2 * math.pi * i / len(labels)
        ux, uy = math.sin(angle), -math.cos(angle)
        side = abs(ux) > 0.2  # etykieta obok węzła, a nie nad nim albo pod nim
        label_w = label_width(text)
        if side:
            limits.append((half_w - label_w) / abs(ux) - reach)
        placed.append((ux, uy, side, label_w))
    radius = math.floor(min(limits))

    nodes = []
    for ux, uy, side, label_w in placed:
        x, y = width / 2 + radius * ux, height / 2 + radius * uy
        edge_x, edge_y = x + reach * ux, y + reach * uy
        if side:
            label_x = edge_x if ux > 0 else edge_x - label_w
            align = "left" if ux > 0 else "right"
        else:
            label_x, align = edge_x - label_w / 2, "center"
        label_y = edge_y + LABEL_H / 2 * (uy if side else math.copysign(1, uy)) - LABEL_H / 2
        nodes.append(Node(*(round(v, 1) for v in (x, y, label_x, label_y, label_w)), align))
    return Layout(width, height, radius, nodes)


def segment(start: tuple[float, float], end: tuple[float, float], trim_start: float, trim_end: float) -> list[float]:
    """Odcinek `[x1, y1, x2, y2]` skrócony do krawędzi kół."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    points = (start[0] + ux * trim_start, start[1] + uy * trim_start, end[0] - ux * trim_end, end[1] - uy * trim_end)
    return [round(value, 1) for value in points]


def badge_points(line: Sequence[float], count: int) -> list[list[float]]:
    """Środki `count` znaczków na linii, rozłożone symetrycznie wokół jej połowy."""
    x1, y1, x2, y2 = line
    length = math.hypot(x2 - x1, y2 - y1)
    shares = [0.5 + (i - (count - 1) / 2) * BADGE_STEP / length for i in range(count)]
    return [[round(x1 + (x2 - x1) * share, 1), round(y1 + (y2 - y1) * share, 1)] for share in shares]


def drawing(
    labels: Sequence[str], edges: Sequence[tuple[int, int]], badges: Sequence[int], width: int, height: int
) -> dict:
    """Komplet współrzędnych jednego pola. `badges` to liczba znaczków na linii każdego węzła."""
    result = layout(labels, width, height)
    points = [(node.x, node.y) for node in result.nodes]
    center = (width / 2, height / 2)
    spokes = [segment(center, point, CENTER_R + CENTER_RING, NODE_R) for point in points]
    return {
        **asdict(result),
        "spokes": spokes,
        "badges": [badge_points(line, count) for line, count in zip(spokes, badges, strict=True)],
        "edges": [segment(points[a], points[b], NODE_R, NODE_R) for a, b in edges],
    }


# --- Komponent ----------------------------------------------------------------


def circle_colors(character: Mapping) -> tuple[str, str]:
    """Tło koła i kolor inicjałów: dom albo `neutral`."""
    house = HOUSES.get(character["house"])
    return (house.c, house.on_c) if house else (COMMON["neutral"], COMMON["on_neutral"])


def affiliation(character: Mapping) -> str:
    """Nazwa domu, a bez domu przynależność (albo pusty tekst)."""
    house = HOUSES.get(character["house"])
    return house.name if house else character["affiliation"] or ""


_HTML = """
<div class="legend"></div>
<div class="scroll"><div class="stage" role="group"></div></div>
<div class="note"><p class="hidden-count"></p><strong></strong><span></span></div>
<ul class="km-sr"></ul>
"""

_CSS = COMPONENT_CSS + f"""
.legend {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 24px; margin-bottom: 10px; }}
.legend > span {{ display: inline-flex; align-items: center; gap: 8px; }}
.sample {{ position: relative; width: 56px; height: {2 * BADGE_R}px; }}
.sample::before {{
  content: ""; position: absolute; left: 0; right: 0; top: {BADGE_R - 1}px; height: 2px; background: var(--km-ink); opacity: .8;
}}
.sample .badge {{ left: 28px; top: {BADGE_R}px; }}
.badge {{
  position: absolute; display: flex; align-items: center; justify-content: center;
  width: {2 * BADGE_R}px; height: {2 * BADGE_R}px; margin: -{BADGE_R}px; border-radius: 50%;
  background: var(--km-card); border: 1.5px solid var(--km-ink);
}}
@media (max-width: 1439.98px) {{
  .legend {{ column-gap: 14px; }}
  .sample {{ width: 40px; }}
  .sample .badge {{ left: 20px; }}
}}
.scroll {{ overflow-x: auto; max-height: var(--ch-stage-height, none); }}
.stage {{ position: relative; margin: 0 auto; }}
svg {{ display: block; fill: none; }}
.stage svg {{ position: absolute; inset: 0; }}
line {{ transition: opacity 150ms; }}
.edge {{ stroke: var(--km-line); stroke-width: 1.5px; }}
.spoke {{ stroke: var(--km-ink); stroke-opacity: .8; }}
.center, .node button {{
  position: absolute; display: flex; align-items: center; justify-content: center; border: 0; padding: 0; border-radius: 50%;
}}
.center {{
  width: {2 * CENTER_R}px; height: {2 * CENTER_R}px; margin: -{CENTER_R}px; font: 700 34px Gelasio, serif;
  box-shadow: 0 0 0 {CENTER_RING}px var(--km-card);
}}
.center:focus-visible {{ outline-offset: {CENTER_RING + 2}px; }}
.node {{ transition: opacity 150ms; cursor: pointer; }}
.node button {{ width: {2 * NODE_R}px; height: {2 * NODE_R}px; margin: -{NODE_R}px; font-size: 18px; font-weight: 600; }}
.label {{
  position: absolute; height: {LABEL_H}px; line-height: {LABEL_H}px; font-size: 15px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.dimmed :is(.node, line):not(.on) {{ opacity: .25; }}
/* Napis o ukrytych relacjach stoi w miejscu opisu i ustępuje mu przy wskazaniu osoby. */
.hidden-count {{ margin: 0; font-size: 14px; color: var(--km-ink2); }}
.hidden-count:empty {{ display: none; }}
.note {{ min-height: 68px; margin-top: 8px; text-align: center; line-height: 1.5; }}
.note strong {{ display: block; font-weight: 600; }}
"""

_JS = """
const SVG = 'http://www.w3.org/2000/svg';
const make = (tag, className, text = '') => {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text;
  return element;
};
const makeSvg = (width, height) => {
  const svg = document.createElementNS(SVG, 'svg');
  svg.setAttribute('width', width);
  svg.setAttribute('height', height);
  svg.setAttribute('aria-hidden', 'true');
  return svg;
};
const makeLine = ([x1, y1, x2, y2], className, width) => {
  const line = document.createElementNS(SVG, 'line');
  Object.entries({ x1, y1, x2, y2, class: className }).forEach(([key, value]) => line.setAttribute(key, value));
  if (width) line.setAttribute('stroke-width', width);
  return line;
};
const place = (element, x, y) => { element.style.left = `${x}px`; element.style.top = `${y}px`; };
const paint = (element, item) => { element.style.background = item.color; element.style.color = item.on_color; };

// `icon` to gotowy HTML z km.ui.icon(), ukryty dla czytników ekranu.
const makeBadge = (type, icon) => {
  const badge = make('span', 'badge');
  badge.dataset.type = type;
  badge.innerHTML = icon;
  return badge;
};

const buildLegend = (legend, items) => legend.replaceChildren(...items.map(({ type, label, icon }) => {
  const row = make('span', '');
  const sample = make('span', 'sample');
  sample.append(makeBadge(type, icon));
  row.append(sample, label);
  return row;
}));

const buildStage = (stage, data, drawing) => {
  const icons = Object.fromEntries(data.legend.map(({ type, icon }) => [type, icon]));
  stage.style.width = `${drawing.width}px`;
  stage.style.height = `${drawing.height}px`;
  const svg = makeSvg(drawing.width, drawing.height);
  svg.append(...drawing.edges.map((points) => makeLine(points, 'edge')));
  svg.append(...drawing.spokes.map((points, i) => {
    const line = makeLine(points, 'spoke', data.nodes[i].line);
    line.dataset.id = data.nodes[i].id;
    return line;
  }));

  const center = make('div', 'center', data.center.initials);
  center.setAttribute('role', 'img');
  center.setAttribute('aria-label', data.center.name);
  center.tabIndex = -1;
  paint(center, data.center);
  place(center, drawing.width / 2, drawing.height / 2);

  const nodes = data.nodes.map((item, i) => {
    const { x, y, label_x, label_y, label_w, align } = drawing.nodes[i];
    const node = make('div', 'node');
    node.dataset.id = item.id;
    const button = make('button', '', item.letter);
    button.type = 'button';
    button.setAttribute('aria-label', `${item.name}, ${item.type_label}`);
    if (item.note) button.setAttribute('aria-describedby', `note-${i}`);
    paint(button, item);
    place(button, x, y);
    const label = make('span', 'label', item.label);
    label.setAttribute('aria-hidden', 'true');
    label.style.width = `${label_w}px`;
    label.style.textAlign = align;
    place(label, label_x, label_y);
    const badges = item.badges.map((type, n) => {
      const badge = makeBadge(type, icons[type]);
      place(badge, ...drawing.badges[i][n]);
      return badge;
    });
    node.append(...badges, button, label);
    return node;
  });
  stage.replaceChildren(svg, center, ...nodes);
};

export default function ({ data, parentElement, setTriggerValue }) {
  const find = (selector) => parentElement.querySelector(selector);
  const stage = find('.stage');
  const root = stage.getRootNode();

  // Wskazana osoba: najpierw kursor, potem fokus klawiatury.
  const show = () => {
    const id = stage.kmHover ?? stage.kmFocus;
    const item = data.nodes.find((node) => node.id === id);
    stage.classList.toggle('dimmed', Boolean(item));
    stage.querySelectorAll('.node, line').forEach((e) => e.classList.toggle('on', Boolean(item) && e.dataset.id === id));
    find('.hidden-count').hidden = Boolean(item);
    find('.note strong').textContent = item ? [item.name, item.house, item.type_label].filter(Boolean).join(' · ') : '';
    find('.note span').textContent = item?.note ?? '';
  };

  const draw = () => {
    const scroll = find('.scroll');
    const room = scroll.clientWidth;
    const tall = parseFloat(getComputedStyle(scroll).maxHeight) || Infinity; // `none`, gdy strona nie ogranicza
    const drawing = data.drawings.find((d) => d.width <= room && d.height <= tall) ?? data.drawings.at(-1);
    const signature = JSON.stringify([data.center, data.nodes, drawing]);
    if (stage.kmSignature === signature) return;
    // Zmiana osoby albo szerokości usuwa przycisk z fokusem. Oddajemy go tej samej
    // osobie: na obwodzie albo, po jej wybraniu, w środku.
    const active = root.activeElement;
    const focused = stage.contains(active) ? active.closest('.node')?.dataset.id ?? data.center.id : null;
    stage.kmSignature = signature;
    stage.kmHover = stage.kmFocus = undefined;
    buildStage(stage, data, drawing);
    if (focused) {
      const same = [...stage.querySelectorAll('.node')].find((node) => node.dataset.id === focused);
      (same?.querySelector('button') ?? stage.querySelector('.center')).focus({ preventScroll: true });
    }
    show();
  };

  const pick = (event) => event.target.closest?.('.node');
  stage.onclick = (event) => {
    const node = pick(event);
    if (!node) return;
    node.querySelector('button').focus({ preventScroll: true });
    setTriggerValue('picked', node.dataset.id);
  };
  stage.onmouseover = (event) => { stage.kmHover = pick(event)?.dataset.id; show(); };
  stage.onmouseleave = () => { stage.kmHover = undefined; show(); };
  stage.onfocusin = null;
  stage.kmListeners?.abort();
  stage.kmListeners = new AbortController();
  const { signal } = stage.kmListeners;
  stage.addEventListener('focusin', (event) => {
    stage.kmFocus = event.target.matches(':focus-visible') ? pick(event)?.dataset.id : undefined;
    show();
  }, { signal });
  stage.addEventListener('focusout', () => { stage.kmFocus = undefined; show(); }, { signal });

  stage.setAttribute('aria-label', data.label);
  buildLegend(find('.legend'), data.legend);
  find('.hidden-count').textContent = data.hidden;
  find('ul').replaceChildren(...data.nodes.map((item, i) => {
    const row = make('li', '', `${[item.name, item.house, item.type_label].filter(Boolean).join(', ')}. `);
    const note = make('span', '', item.note);
    note.id = `note-${i}`;
    row.append(note);
    return row;
  }));
  draw();

  stage.kmObserver?.disconnect();
  stage.kmObserver = new ResizeObserver(draw);
  stage.kmObserver.observe(find('.scroll'));
  window.addEventListener('resize', draw, { signal }); // zmiana samej wysokości okna
  return () => { stage.kmObserver.disconnect(); stage.kmListeners.abort(); };
}
"""

_component = st.components.v2.component("km_relation_graph", html=_HTML, css=_CSS, js=_JS)


def hidden_text(count: int) -> str:
    """Napis o relacjach, które nie zmieściły się na okręgu. Pusty, gdy widać wszystkie."""
    if not count:
        return ""
    return f"Ukryto {count} {plural_pl(count, 'słabszą relację', 'słabsze relacje', 'słabszych relacji')}"


def relation_graph(
    character: Mapping,
    characters: Mapping[str, Mapping],
    relations: Sequence[Mapping],
    *,
    key: str,
    on_pick: Callable[[str], None],
) -> None:
    """Rysuje sieć osoby `character`. `characters` to słownik `id` → rekord.

    Wybór trzyma strona: `on_pick(id)` działa przed kolejnym przebiegiem.
    """
    shown, hidden = neighbours(character["id"], characters, relations)
    edges = ring_edges([n.person["id"] for n in shown], relations)
    labels = [n.person["short_name"] for n in shown]
    badges = [len(BADGES[n.relation["type"]]) for n in shown]

    def node(neighbour: Neighbour) -> dict:
        person, relation = neighbour.person, neighbour.relation
        color, on_color = circle_colors(person)
        return {
            "id": person["id"],
            "name": person["name"],
            "label": person["short_name"],
            "letter": person["short_name"][0].upper(),
            "house": affiliation(person),
            "color": color,
            "on_color": on_color,
            "badges": BADGES[relation["type"]],
            "type_label": neighbour.type_label,
            "line": 1 + (relation["strength"] or 1) * 0.5,
            "note": relation["note"] or "",
        }

    def picked() -> None:
        person_id = st.session_state[key].get("picked")
        if person_id in characters:
            on_pick(person_id)

    color, on_color = circle_colors(character)
    _component(
        key=key,
        data={
            "label": f"Relacje: {character['name']}",
            "legend": [{"type": key, "label": label, "icon": icon(name, 16)} for key, (label, name) in TYPES.items()],
            "center": {
                "id": character["id"],
                "name": character["name"],
                "initials": character["initials"],
                "color": color,
                "on_color": on_color,
            },
            "nodes": [node(neighbour) for neighbour in shown],
            "drawings": [drawing(labels, edges, badges, *size) for size in SIZES],
            "hidden": hidden_text(hidden),
        },
        on_picked_change=picked,
    )

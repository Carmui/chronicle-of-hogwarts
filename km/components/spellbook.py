"""Otwarta księga: zaklęcie z ruchem różdżki i wykresem użyć albo eliksir (komponent v2)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from html import escape

import streamlit as st

from km.components.potion_shelf import bottle_svg
from km.ui import COMPONENT_CSS, sample_text, source_url, volume_squares

KINDS = {
    "defensive": "Defensive spell",
    "offensive": "Offensive spell",
    "utility": "Utility spell",
    "transfiguration": "Transfiguration",
    "unforgivable": "Unforgivable Curse",
}
NO_DATA = "<p>No data</p>"
# Podpis z odnośnikiem stoi pod wykresem, gdy rekord ma to źródło, a liczby nie są przykładowe.
SOURCE_URL = "https://public.tableau.com/app/profile/skybjohnson/viz/TheSpellsofHarryPotter/HarryPotterSpells"
SOURCE_HTML = (
    f'<p class="km-sample">Counts: Skyler Johnson, <a href="{SOURCE_URL}" target="_blank" rel="noopener">'
    "“The Spells of Harry Potter”</a>, Tableau Public (2016), with our corrections</p>"
)
STAR = "M0 -8Q1.2 -1.2 8 0Q1.2 1.2 0 8Q-1.2 1.2 -8 0Q-1.2 -1.2 0 -8Z"


def chart_html(uses: Sequence[int], note: str) -> str:
    """Wykres łodyg. Wysokości są względne wobec największej wartości, same zera dają pustą oś."""
    highest = max(uses, default=0)
    columns = []
    for number, value in enumerate(uses, start=1):
        mark = f'<svg class="star" viewBox="-8 -8 16 16"><path d="{STAR}"/></svg><i class="stem"></i>' if value else '<i class="dot"></i>'
        share = value / highest if highest else 0
        columns.append(
            f'<div class="column" style="--share:{share:.3f}"><span class="value">{value}</span>{mark}'
            f'<span class="number">{number}</span></div>'
        )
    text = ", ".join(f"book {number}: {value}" for number, value in enumerate(uses, start=1))
    sample = f'<p class="km-sample">{escape(note)}</p>' if note else ""
    return f'<div class="chart" role="img" aria-label="Number of mentions, {text}">{"".join(columns)}</div>{sample}'


def _mentions_html(spell: Mapping, meta: Mapping) -> str:
    """Wykres z podpisem. Pusta lista to brak danych, a nie same zera."""
    if not spell["uses_by_volume"]:
        return NO_DATA
    sourced = not meta.get("is_sample") and source_url(spell["source"], SOURCE_URL)
    return chart_html(spell["uses_by_volume"], sample_text(meta)) + (SOURCE_HTML if sourced else "")


def _wand_html(path: str) -> str:
    # Położenie kół, gwiazdki i podpisu liczy skrypt ze ścieżki.
    return (
        '<div class="wand"><div class="field"><svg viewBox="0 0 380 150" aria-hidden="true">'
        f'<path class="trace" d="{escape(path)}"/><circle class="from" r="5"/><path class="to" d="{STAR}"/></svg>'
        '<span class="start">start</span></div></div><p class="km-sample">Illustrative drawing</p>'
    )


def _turn_html(found: Sequence[Mapping], opened: Mapping, labels: tuple[str, str]) -> tuple[str, str]:
    """Stopki lewej i prawej strony. Przy jednej pozycji nie ma czego przewracać."""
    ids = [item["id"] for item in found]
    if len(ids) < 2 or opened["id"] not in ids:
        return "", ""
    index = ids.index(opened["id"])
    previous, following = found[index - 1], found[(index + 1) % len(found)]
    return (
        f'<div class="turn"><button type="button" data-turn="{previous["id"]}" data-focus="previous" '
        f'aria-label="{labels[0]}: {escape(previous["name"])}">← {escape(previous["name"])}</button>'
        f"<span>{index + 1} of {len(found)}</span></div>",
        f'<div class="turn end"><button type="button" data-turn="{following["id"]}" data-focus="next" '
        f'aria-label="{labels[1]}: {escape(following["name"])}">{escape(following["name"])} →</button></div>',
    )


def spell_html(spell: Mapping, meta: Mapping, people: Mapping[str, Mapping], found: Sequence[Mapping]) -> str:
    """Dwie strony zaklęcia. `found` to lista ze spisu, po której chodzi przewracanie stron."""
    left_turn, right_turn = _turn_html(found, spell, ("Previous spell", "Next spell"))
    cast_by = "".join(
        f'<button type="button" class="person" data-person="{person_id}">{escape(people[person_id]["short_name"])}</button>'
        for person_id in spell["cast_by"]
    )
    return (
        f'<div class="page left"><p class="kind">{KINDS[spell["category"]]}</p><h2>{escape(spell["name"])}</h2>'
        f'<p>{escape(spell["description"])}</p><h3>Wand movement</h3>{_wand_html(spell["wand_path"])}{left_turn}</div>'
        f'<div class="page right"><h3>Mentions in each book</h3>'
        f'{_mentions_html(spell, meta)}'
        f'<h3>Who casts it</h3>{f"<div class=people>{cast_by}</div>" if cast_by else NO_DATA}{right_turn}</div>'
    )


def potion_html(potion: Mapping, potions: Sequence[Mapping] = ()) -> str:
    """Dwie strony eliksiru. `potions` to kolejność z szafki, po której chodzi przewracanie stron."""
    left_turn, right_turn = _turn_html(potions, potion, ("Previous potion", "Next potion"))
    ingredients = "".join(f"<li>{escape(item)}</li>" for item in potion["ingredients"])
    return (
        f'<div class="page left"><p class="kind">Potion</p><h2>{escape(potion["name"])}</h2><p>{escape(potion["effect"])}</p>'
        f'<h3>Appearance</h3><p>{escape(potion["appearance"])}</p>{bottle_svg(potion)}{left_turn}</div>'
        f'<div class="page right"><h3>Ingredients</h3>{f"<ul>{ingredients}</ul>" if ingredients else NO_DATA}'
        f'<h3>Appears in books</h3>{volume_squares(potion["volumes"])}{right_turn}</div>'
    )


_HTML = '<div class="book" role="region" aria-label="Spellbook"></div>'

# Wysokość podaje strona w `--sp-book-height`. Rysunek i wykres biorą miejsce, które zostaje po tekście.
_CSS = COMPONENT_CSS + """
.book {
  position: relative; display: grid; grid-template-columns: 1fr 1fr; height: var(--sp-book-height, 560px); padding: 18px;
  border-radius: 20px; background: var(--km-d); box-shadow: 0 3px 6px rgb(43 38 34 / .25);
}
.page {
  display: flex; flex-direction: column; min-width: 0; min-height: 0; padding: 20px 28px 12px; background: var(--km-card);
  overflow-wrap: break-word;
}
.left {
  padding-right: 34px; border-radius: 8px 0 0 8px; border-right: 1px solid #CDBE9A;
  background: linear-gradient(to left, #E9DDBF, transparent 90px) var(--km-card);
}
.right { padding-left: 34px; border-radius: 0 8px 8px 0; background: linear-gradient(to right, #E9DDBF, transparent 90px) var(--km-card); }
.page > * { flex: none; }
p, h2, h3, ul { margin: 0; }
p { font-size: 16px; line-height: 1.5; }
.kind { font-size: 15px; font-weight: 500; line-height: 1.4; color: var(--km-t); }
h2 { margin: 2px 0 4px; font: 700 34px/1.2 Gelasio, serif; color: var(--km-d); }
h3 { font: 700 20px/1.3 Gelasio, serif; color: var(--km-d); }
p + h3, ul + h3, .km-sample + h3 { margin-top: 10px; }
.km-sample a { color: var(--km-t); }

.wand { flex: 1 1 0; min-height: 0; margin: 6px 0 2px; display: flex; align-items: center; justify-content: center; container-type: size; }
.field { position: relative; width: min(100cqw, 100cqh * 380 / 150); aspect-ratio: 380 / 150; }
.field svg { display: block; width: 100%; height: 100%; overflow: visible; }
.trace { fill: none; stroke: var(--km-t); stroke-width: 4; stroke-linecap: round; stroke-dasharray: 0 10; }
.from, .to { fill: var(--km-t); }
.start { position: absolute; font-size: 12.5px; line-height: 1.2; color: var(--km-ink2); }
.start[data-side="below"] { transform: translate(-50%, 9px); }
.start[data-side="above"] { transform: translate(-50%, calc(-100% - 9px)); }
.start[data-side="left"] { transform: translate(calc(-100% - 11px), -50%); }
.start[data-side="right"] { transform: translate(11px, -50%); }

.chart { position: relative; display: flex; flex: 0 1 320px; min-height: 0; margin: 8px 0 6px; }
.chart::before { content: ""; position: absolute; inset: auto 0 28px; border-top: 2px solid #A08B62; }
.column {
  position: relative; flex: 1 1 0; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; padding-bottom: 29px;
}
.value { font-size: 15px; font-weight: 600; line-height: 1.3; }
.star { flex: none; width: 16px; height: 16px; margin-bottom: -8px; fill: var(--km-t); }
/* 44 px to miejsce na gwiazdkę i liczbę nad najwyższą łodygą. */
.stem { flex: none; width: 2px; height: calc((100% - 44px) * var(--share)); min-height: 6px; background: var(--km-t); }
.dot { width: 8px; height: 8px; margin: 4px 0 -4px; border-radius: 50%; background: #A09A8E; }
.number { position: absolute; bottom: 0; font-size: 14px; line-height: 20px; color: var(--km-ink2); }

.people { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
.person { min-height: 36px; padding: 6px 14px; border: 1px solid var(--km-line); border-radius: 999px; background: var(--km-bg); font-weight: 500; }
.person:hover { border-color: var(--km-t); }

.turn { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: auto; padding-top: 6px; color: var(--km-ink2); }
.turn.end { justify-content: flex-end; }
.turn span { flex: none; }
.turn button { min-height: 30px; padding: 4px 6px; margin: 0 -6px; border: 0; border-radius: 6px; background: none; font-weight: 500; text-align: left; color: var(--km-t); }
.turn button:hover { text-decoration: underline; }

/* Naczynie wypełnia lewą stronę do stopki, tak jak ruch różdżki przy zaklęciu. */
.left > .bottle { flex: 1 1 0; width: 100%; min-height: 0; margin: 20px 0 10px; }
ul { padding: 4px 0 0 20px; font-size: 16px; line-height: 1.65; }
h3 + div { margin-top: 6px; }
/* Kwadraty z `volume_squares` są jasne pod ciemną kartę postaci, a tu leżą na jasnej kartce. */
[aria-label^="Book "] { opacity: 1 !important; color: var(--km-ink2) !important; }
[aria-label$=": appears"] { background: var(--km-t) !important; border-color: var(--km-t) !important; color: #FFFFFF !important; }

/* Niska kartka: ciaśniejsze pigułki zostawiają miejsce na wykres także przy 14 osobach. */
@media (min-width: 1280px) and (max-width: 1535.98px) {
  .people { gap: 5px; }
  .person { min-height: 28px; padding: 2px 9px; font-size: 14px; line-height: 1.5; }
}
@media (min-width: 1536px) {
  .page { padding-top: 28px; padding-bottom: 16px; }
  p + h3, ul + h3, .km-sample + h3 { margin-top: 16px; }
}
/* Dwuwyrazowa nazwa mieści się w jednym wierszu przy oknie 1600 px. */
@media (min-width: 1536px) and (max-width: 1699.98px) {
  .left { padding-left: 24px; padding-right: 30px; }
}
@media (max-width: 899.98px) {
  .book { grid-template-columns: minmax(0, 1fr); height: auto; }
  .left, .right { padding: 20px; border: 0; border-radius: 8px 8px 0 0; background: var(--km-card); }
  .right { border-radius: 0 0 8px 8px; border-top: 1px solid var(--km-line); }
  .wand { flex: none; height: 170px; }
  .chart { flex: none; height: 230px; }
  .turn { padding-top: 14px; }
  .left > .bottle { flex: none; height: 180px; }
}
@media (max-width: 499.98px) { h2 { font-size: 27px; } }
"""

_JS = """
// Środek podpisu „start” względem początku ruchu, w jednostkach rysunku.
const SIDES = { below: [0, 24], above: [0, -24], left: [-34, 0], right: [34, 0] };

const placeWand = (field) => {
  const trace = field.querySelector('.trace');
  const length = trace.getTotalLength();
  const from = trace.getPointAtLength(0);
  const to = trace.getPointAtLength(length);
  // Podpis staje po pierwszej stronie, na której linia przez niego nie przechodzi.
  const points = Array.from({ length: Math.ceil(length / 5) }, (_, i) => trace.getPointAtLength(i * 5));
  const hits = ([dx, dy]) => points.filter((p) =>
    Math.abs(p.x - from.x - dx) < 25 && Math.abs(p.y - from.y - dy) < 14).length;
  const sides = Object.keys(SIDES).filter((side) => side !== 'below' || from.y < 125);
  const side = sides.reduce((best, next) => (hits(SIDES[next]) < hits(SIDES[best]) ? next : best));
  field.querySelector('.from').setAttribute('transform', `translate(${from.x} ${from.y})`);
  field.querySelector('.to').setAttribute('transform', `translate(${to.x} ${to.y}) scale(1.4)`);
  const label = field.querySelector('.start');
  label.style.left = `${from.x / 3.8}%`;
  label.style.top = `${from.y / 1.5}%`;
  label.dataset.side = side;
};

export default function ({ data, parentElement, setTriggerValue }) {
  const book = parentElement.querySelector('.book');
  if (book.kmHtml !== data.html) {
    // Po przewróceniu strony fokus zostaje na tej samej strzałce.
    const active = parentElement.activeElement ?? document.activeElement;
    const focus = book.contains(active) ? active.dataset.focus : null;
    book.innerHTML = data.html;
    book.kmHtml = data.html;
    book.querySelectorAll('.field').forEach(placeWand);
    if (focus) book.querySelector(`[data-focus="${focus}"]`)?.focus({ preventScroll: true });
  }
  book.onclick = (event) => {
    const button = event.target.closest('button');
    if (button?.dataset.turn) setTriggerValue('turned', button.dataset.turn);
    if (button?.dataset.person) setTriggerValue('person', button.dataset.person);
  };
}
"""

_component = st.components.v2.component("km_spellbook", html=_HTML, css=_CSS, js=_JS)


def spellbook(html: str, *, key: str, on_turn: Callable[[str], None]) -> str | None:
    """Rysuje strony ze `spell_html()` albo `potion_html()`.

    `on_turn(id)` dostaje zaklęcie albo eliksir z sąsiedniej strony przed kolejnym przebiegiem.
    Zwraca `id` postaci z „Who casts it” tylko w przebiegu po kliknięciu.
    """

    def turned() -> None:
        if spell_id := st.session_state[key].get("turned"):
            on_turn(spell_id)

    result = _component(key=key, data={"html": html}, on_turned_change=turned, on_person_change=lambda: None)
    return result.person

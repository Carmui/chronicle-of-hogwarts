"""Potion cabinet: naczynia na drewnianych półkach (komponent v2)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from html import escape

import streamlit as st

from km.theme import COMMON
from km.ui import COMPONENT_CSS

PER_SHELF = 2
CORK, OUTLINE = COMMON["wood_dark"], "#8C7A57"
INSIDE = "#5C4023"  # wnętrze szafki

# Szkło w polu 104×132: obrys razem z szyjką i pionowy refleks.
SHAPES = {
    "cone": ("M41 27V48L5 116Q1 129 13 129H91Q103 129 99 116L63 48V27Z", "M27 92V114"),
    "round": ("M41 27V47.5A41 41 0 1 0 63 47.5V27Z", "M23 78V98"),
    "square": ("M41 27V39H23Q13 39 13 49V119Q13 129 23 129H81Q91 129 91 119V49Q91 39 81 39H63V27Z", "M25 58V114"),
}
LEVEL = 72  # poziom płynu jest ozdobą, taką samą w każdym naczyniu


def bottle_svg(potion: Mapping) -> str:
    """Rysunek naczynia, ten sam w szafce i w księdze."""
    glass, shine = SHAPES[potion["bottle"]]
    clip = f"glass-{potion['id']}"
    return (
        '<svg class="bottle" viewBox="0 0 104 132" aria-hidden="true">'
        f'<clipPath id="{clip}"><path d="{glass}"/></clipPath>'
        f'<rect x="41" y="1" width="22" height="22" rx="3" fill="{CORK}"/>'
        f'<path d="{glass}" fill="{COMMON["card"]}" fill-opacity=".78"/>'
        f'<g clip-path="url(#{clip})"><rect y="{LEVEL}" width="104" height="60" fill="{potion["color"] or COMMON["line"]}"/>'
        f'<rect y="{LEVEL}" width="104" height="4" fill="#FFFFFF" fill-opacity=".35"/></g>'
        '<g fill="#FFFFFF" fill-opacity=".5"><circle cx="47" cy="86" r="3.5"/><circle cx="62" cy="99" r="5.5"/></g>'
        f'<path d="{shine}" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"/>'
        f'<path d="{glass}" fill="none" stroke="{OUTLINE}" stroke-width="3" stroke-linejoin="round"/>'
        f'<rect x="35" y="20" width="34" height="7" rx="3" fill="{OUTLINE}"/></svg>'
    )


def shelf_html(potions: Sequence[Mapping]) -> str:
    """Półki po dwa naczynia. Ostatnia może mieć jedno."""
    shelves = []
    for start in range(0, len(potions), PER_SHELF):
        spots = "".join(
            f'<button type="button" data-id="{escape(potion["id"])}" aria-label="{escape(potion["name"])}">'
            f'{bottle_svg(potion)}<span class="front"><span class="label">{escape(potion["name"])}</span></span></button>'
            for potion in potions[start : start + PER_SHELF]
        )
        count = len(potions[start : start + PER_SHELF])
        shelves.append(f'<div class="shelf" style="--count:{count}">{spots}</div>')
    return "".join(shelves)


_HTML = '<div class="case" role="group" aria-label="Potion cabinet"></div>'

# Od 1536 px szafka z ramą i ciemnym wnętrzem, niżej jedna listwa, a poniżej 900 px listwy po dwa naczynia.
# Wysokość podaje strona w `--sp-shelf-height`.
_CSS = COMPONENT_CSS + f"""
.case {{ display: flex; height: var(--sp-shelf-height, 148px); }}
.shelf {{ position: relative; display: flex; flex: var(--count) 1 0; min-width: 0; }}
.shelf::before {{
  content: ""; position: absolute; inset: auto 0 0; height: var(--front, 40px);
  background: linear-gradient({COMMON['wood']}, {COMMON['wood_dark']}); border-top: 3px solid #C09A68;
}}
.shelf:first-child::before {{ border-radius: 4px 0 0 6px; }}
.shelf:last-child::before {{ border-radius: 0 4px 6px 0; }}
.shelf:only-child::before {{ border-radius: 4px 4px 6px 6px; }}
button {{
  position: relative; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
  flex: 1 1 0; min-width: 0; height: 100%; padding: 4px 0 0; border: 0; border-radius: 8px; background: none;
}}
.shelf button:focus-visible {{ outline-offset: -2px; z-index: 1; }}
.bottle {{ flex: 0 1 94px; min-height: 0; max-width: 100%; transition: transform 150ms; }}
button:is(:hover, :focus-visible, [aria-pressed="true"]) .bottle {{ transform: translateY(-4px); }}
.front {{ flex: none; display: flex; align-items: center; justify-content: center; width: 100%; height: var(--front, 40px); padding-top: 3px; }}
.label {{
  max-width: min(100%, 130px); min-height: 24px; padding: 2px 7px; border: 2px solid #75532C; border-radius: 4px; background: var(--km-card);
  color: var(--km-ink); font-size: 13px; font-weight: 500; line-height: 1.1; text-align: center;
  align-content: center; text-wrap: balance;
}}
/* Eliksir spoza wybranego tomu. Nazwa zostaje czytelna, a otwarte naczynie wyraźne. */
.dim:not([aria-pressed="true"]) .bottle {{ opacity: .3; }}
button[aria-pressed="true"] .label {{ border-color: var(--km-t); box-shadow: 0 0 0 1px var(--km-t); }}

@media (min-width: 1536px) {{
  .case {{
    flex-direction: column; border: 12px solid {COMMON['wood_dark']}; border-radius: 8px;
    background: linear-gradient(90deg, #4A3218, {INSIDE} 12%, {INSIDE} 88%, #4A3218); box-shadow: 0 3px 6px rgb(43 38 34 / .25);
  }}
  .shelf {{ flex: 1 1 0; min-height: 0; }}
  .shelf:nth-child(n)::before {{ border-radius: 0; }}
  button {{ flex: 0 0 50%; }}
  .shelf button:focus-visible {{ outline-color: var(--km-on-dark); }}
  .bottle {{ flex-basis: 130px; }}
}}
/* Węższe miejsca: nazwa może mieć dwa wiersze. */
@media (max-width: 1279.98px) {{ .case {{ --front: 54px; }} }}
@media (max-width: 899.98px) {{
  .case {{ flex-direction: column; gap: 20px; height: auto; }}
  .shelf {{ flex: none; height: 150px; }}
  .shelf:nth-child(n)::before {{ border-radius: 4px 4px 6px 6px; }}
}}
"""

_JS = """
export default function ({ data, parentElement, setTriggerValue }) {
  const group = parentElement.querySelector('.case');
  // Naczynia budujemy od nowa tylko po zmianie danych, żeby wybór nie gubił fokusu.
  if (group.kmHtml !== data.html) {
    group.innerHTML = data.html;
    group.kmHtml = data.html;
  }
  group.querySelectorAll('button').forEach((button) => {
    button.setAttribute('aria-pressed', String(button.dataset.id === data.selected));
    const dim = data.dimmed.includes(button.dataset.id);
    button.classList.toggle('dim', dim);
    if (dim) button.setAttribute('aria-description', 'Does not appear in the chosen book');
    else button.removeAttribute('aria-description');
  });
  group.onclick = (event) => {
    const button = event.target.closest('button');
    if (button) setTriggerValue('picked', button.dataset.id);
  };
}
"""

_component = st.components.v2.component("km_potion_shelf", html=_HTML, css=_CSS, js=_JS)


def potion_shelf(
    potions: Sequence[Mapping],
    selected: str | None,
    dimmed: Sequence[str] = (),
    *,
    key: str,
    on_pick: Callable[[str], None],
) -> None:
    """Rysuje rekordy z `load_potions()`. Naczynia z `dimmed` są przygaszone. `on_pick(id)` działa przed kolejnym przebiegiem."""
    ids = {potion["id"] for potion in potions}

    def picked() -> None:
        potion_id = st.session_state[key].get("picked")
        if potion_id in ids:
            on_pick(potion_id)

    _component(key=key, data={"html": shelf_html(potions), "selected": selected, "dimmed": list(dimmed)}, on_picked_change=picked)

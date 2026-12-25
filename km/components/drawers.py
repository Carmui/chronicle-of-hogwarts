"""Szuflady regału pod półką z tomami: liczby ze zbiorów i przejście na ich strony (komponent v2)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass

import streamlit as st

from km.theme import COMMON
from km.ui import COMPONENT_CSS

BRASS, BRASS_DARK = "#D2AE6D", "#8F6B32"
INSIDE = "#2E1F10"  # ciemne wnętrze widoczne po wysunięciu szuflady


@dataclass(frozen=True)
class Drawer:
    """Jedna szuflada. `id` wraca po kliknięciu, a `text` stoi na etykiecie za liczbą."""

    id: str
    count: int
    text: str
    page: str  # nazwa strony dla czytników ekranu


_HTML = '<div class="case" role="group" aria-label="Szuflady regału"></div>'

_CSS = COMPONENT_CSS + f"""
/* Ruch szuflady wychodzi poza listwę, więc cień regału potrzebuje miejsca na dole. */
.case {{
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; padding: 8px 14px 12px; margin-bottom: 10px;
  background: linear-gradient({COMMON['wood_dark']}, #75532C); border-radius: 0 0 8px 8px;
  box-shadow: 0 6px 8px -2px rgb(43 38 34 / .3);
}}
.drawer {{ position: relative; height: 68px; padding: 0; border: 0; border-radius: 4px; background: {INSIDE}; }}
.drawer:focus-visible {{ outline-color: var(--km-on-dark); z-index: 1; }}
.file {{ position: absolute; top: 4px; height: 20px; border-radius: 3px 3px 0 0; background: var(--km-card); }}
.file:nth-child(1) {{ left: 6%; right: 6%; background: #D9CBA6; }}
.file:nth-child(2) {{ left: 12%; width: 22%; top: 2px; background: #EADFC0; }}
.file:nth-child(3) {{ right: 14%; width: 26%; top: 3px; }}
.front {{
  position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
  border-radius: 4px; background: linear-gradient(#BC935F, #9D7544);
  box-shadow: inset 0 0 0 1px #6B4A24, inset 0 2px 0 1px rgb(255 255 255 / .22), inset 0 -2px 0 1px rgb(43 38 34 / .18);
  transition: transform 180ms ease-out, box-shadow 180ms ease-out;
}}
.front::before {{
  content: ""; position: absolute; inset: 5px; border-radius: 3px;
  box-shadow: 0 0 0 1px rgb(43 38 34 / .28), 0 1px 0 1px rgb(255 255 255 / .16);
}}
.drawer:is(:hover, :focus-visible) .front {{
  transform: translateY(12px);
  box-shadow: inset 0 0 0 1px #6B4A24, inset 0 2px 0 1px rgb(255 255 255 / .22), 0 7px 9px -2px rgb(43 38 34 / .5);
}}
/* Mosiężna ramka z etykietą, a pod nią uchwyt. */
.label {{
  position: relative; display: flex; align-items: baseline; justify-content: center; gap: 7px; min-width: 206px; padding: 2px 14px 3px;
  border-radius: 3px; background: var(--km-card); color: var(--km-ink); font-size: 15px; font-weight: 500; line-height: 1.3; white-space: nowrap;
  box-shadow: inset 0 1px 2px rgb(43 38 34 / .35), 0 0 0 3px {BRASS}, 0 0 0 4px {BRASS_DARK};
}}
.label strong {{ font: 700 21px/1.15 Gelasio, serif; color: var(--km-t); }}
.pull {{
  position: relative; width: 46px; height: 11px; margin-top: 4px; border-radius: 0 0 23px 23px;
  background: linear-gradient({BRASS}, {BRASS_DARK}); box-shadow: 0 2px 2px rgb(43 38 34 / .4);
}}
@media (max-width: 1439.98px) {{ .label {{ min-width: 178px; padding: 2px 8px 3px; }} }}
@media (max-width: 759.98px) {{ .case {{ grid-template-columns: 1fr; }} }}
"""

_JS = """
const make = (tag, className, text = '') => {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text;
  return element;
};

const buildDrawer = (item) => {
  const drawer = make('button', 'drawer');
  drawer.type = 'button';
  drawer.dataset.id = item.id;
  drawer.setAttribute('aria-label', `${item.page}: ${item.count} ${item.text}`);
  const label = make('span', 'label');
  label.append(make('strong', '', item.count), make('span', '', item.text));
  const front = make('span', 'front');
  front.append(label, make('span', 'pull'));
  drawer.append(make('span', 'file'), make('span', 'file'), make('span', 'file'), front);
  return drawer;
};

export default function ({ data, parentElement, setTriggerValue }) {
  const group = parentElement.querySelector('.case');
  group.replaceChildren(...data.drawers.map(buildDrawer));
  group.onclick = (event) => {
    const drawer = event.target.closest('button');
    if (drawer) setTriggerValue('picked', drawer.dataset.id);
  };
}
"""

_component = st.components.v2.component("km_drawers", html=_HTML, css=_CSS, js=_JS)


def drawers(items: Sequence[Drawer], *, key: str) -> str | None:
    """Rysuje szuflady. Zwraca `id` szuflady tylko w przebiegu po kliknięciu."""
    result = _component(key=key, data={"drawers": [asdict(item) for item in items]}, on_picked_change=lambda: None)
    return result.picked if result.picked in {item.id for item in items} else None

"""Koperta z listem i pieczęcią, która otwiera quiz (komponent v2)."""

from __future__ import annotations

import streamlit as st

from km.theme import get_house
from km.ui import COMPONENT_CSS, icon

SEAL_LABEL = "Break the seal and start the quiz"

_HTML = f"""
<div class="stack">
<div class="letter">
  <h2>Which house do you belong to?</h2>
  <p>Seven questions from the Sorting Hat. The result sets the theme.</p>
</div>
<div class="envelope">
  <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 0L52 52L0 100Z"/>
    <path d="M100 0L48 52L100 100Z"/>
    <path d="M0 100L50 42L100 100Z"/>
  </svg>
  <button type="button" aria-label="{SEAL_LABEL}">
    <span class="seal"></span>
    <span>{SEAL_LABEL}</span>
  </button>
</div>
</div>
"""

_CSS = COMPONENT_CSS + """
/* Wysokość przechodzi przez opakowania Streamlita, więc koperta równa się z sąsiednią kartą. */
div:has(.stack) { height: 100%; }
.stack { height: 100%; display: flex; flex-direction: column; }
/* List sięga za pieczęć, a jego dół zasłaniają klapy koperty. */
.letter {
  flex: 1; margin: 0 28px; padding: 22px 24px 112px; text-align: center;
  background: var(--km-card); border: 1px solid var(--km-line); border-bottom: 0; border-radius: 16px 16px 0 0;
}
h2 { margin: 0; font: 700 24px/1.2 Gelasio, serif; color: var(--km-t); text-wrap: balance; }
p { margin: 10px 0 0; font-size: 16px; line-height: 1.5; text-wrap: balance; }
.envelope { position: relative; height: 220px; margin-top: -150px; }
.envelope svg { position: absolute; inset: 0; width: 100%; height: 100%; border-radius: 0 0 16px 16px; }
path { fill: #EADFC0; stroke: #CDBD92; stroke-width: 1px; vector-effect: non-scaling-stroke; }
button {
  position: absolute; left: 50%; bottom: 18px; transform: translateX(-50%); padding: 4px 10px;
  display: flex; flex-direction: column; align-items: center; gap: 12px;
  background: none; border: 0; border-radius: 10px; font-size: 16px; font-weight: 600; color: var(--km-d); white-space: nowrap;
}
.seal {
  display: flex; align-items: center; justify-content: center; width: 84px; height: 84px; border-radius: 50%;
  background: var(--km-t); transition: background-color 150ms;
}
button:hover .seal { background: var(--km-d); }
"""

_JS = """
export default function ({ data, parentElement, setTriggerValue }) {
  parentElement.querySelector('.seal').innerHTML = data.icon;
  parentElement.querySelector('button').onclick = () => setTriggerValue('opened', true);
}
"""

_component = st.components.v2.component("km_envelope", html=_HTML, css=_CSS, js=_JS)


def envelope(*, key: str) -> bool:
    """Rysuje kopertę. Zwraca `True` tylko w przebiegu po złamaniu pieczęci."""
    result = _component(
        key=key,
        data={"icon": icon(get_house().icon, 52, "#FFFFFF")},
        height="stretch",
        on_opened_change=lambda: None,
    )
    return bool(result.opened)

"""Przewijana lista wyboru dla Postaci i Zaklęć (komponent v2)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass

import streamlit as st

from km.ui import COMPONENT_CSS


@dataclass(frozen=True)
class PickRow:
    """Wiersz listy. Koło z inicjałami pojawia się tylko, gdy podano `initials`."""

    id: str
    title: str
    subtitle: str
    initials: str | None = None
    color: str | None = None  # tło koła: `c` domu albo `neutral`
    on_color: str | None = None  # kolor inicjałów: `on_c` domu albo `on_neutral`


_HTML = '<div class="list" role="group"></div>'

_CSS = COMPONENT_CSS + """
.list { overflow-y: auto; padding: 4px; }
.item { padding: 3px 0; border-bottom: 1px solid var(--km-line); }
.item:last-child { border-bottom: 0; }
.dot {
  display: flex; align-items: center; justify-content: center; flex: none;
  width: 36px; height: 36px; border-radius: 50%; font-size: 14px; font-weight: 600;
}
.text { min-width: 0; overflow-wrap: anywhere; line-height: 1.35; }
.title { display: block; font-size: 16px; font-weight: 600; }
.subtitle { display: block; font-size: 14px; color: var(--km-ink2); }
"""

_JS = """
const span = (className, text) => {
  const element = document.createElement('span');
  element.className = className;
  element.textContent = text;
  return element;
};

const buildRow = (row) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'km-row';
  button.dataset.id = row.id;
  if (row.initials) {
    const dot = span('dot', row.initials);
    dot.setAttribute('aria-hidden', 'true');
    dot.style.background = row.color;
    dot.style.color = row.on_color;
    button.append(dot);
  }
  const text = span('text', '');
  text.append(span('title', row.title), span('subtitle', row.subtitle));
  button.append(text);
  const item = document.createElement('div');
  item.className = 'item';
  item.append(button);
  return item;
};

export default function ({ data, parentElement, setTriggerValue }) {
  const list = parentElement.querySelector('.list');
  list.style.height = data.height;
  list.setAttribute('aria-label', data.label);

  // Wiersze budujemy od nowa tylko po zmianie danych, żeby wybór nie gubił
  // fokusu ani położenia przewijania.
  const signature = JSON.stringify(data.rows);
  const rebuilt = list.kmSignature !== signature;
  if (rebuilt) {
    const hadFocus = list.contains(parentElement.activeElement ?? document.activeElement);
    list.replaceChildren(...data.rows.map(buildRow));
    list.kmSignature = signature;
    list.kmRefocus = hadFocus;
  }

  const buttons = [...list.querySelectorAll('button')];
  const selected = buttons.find((button) => button.dataset.id === data.selected);
  // Jeden przystanek tabulatora na całą listę, dalej prowadzą strzałki.
  const setStop = (target) => buttons.forEach((b) => { b.tabIndex = b === target ? 0 : -1; });

  buttons.forEach((button) => {
    if (button === selected) button.setAttribute('aria-current', 'true');
    else button.removeAttribute('aria-current');
  });

  if (rebuilt || list.kmSelected !== data.selected) {
    setStop(selected ?? buttons[0]);
    if (selected) {
      const box = list.getBoundingClientRect();
      const row = selected.getBoundingClientRect();
      if (row.top < box.top || row.bottom > box.bottom) {
        list.scrollTop += row.top - box.top - (box.height - row.height) / 2;
      }
    }
    if (list.kmRefocus) (selected ?? buttons[0])?.focus({ preventScroll: true });
    list.kmRefocus = false;
    list.kmSelected = data.selected;
  }

  list.onclick = (event) => {
    const button = event.target.closest('button');
    if (button) setTriggerValue('picked', button.dataset.id);
  };
  list.onkeydown = (event) => {
    const index = buttons.indexOf(event.target.closest('button'));
    const target = {
      ArrowDown: Math.min(index + 1, buttons.length - 1),
      ArrowUp: Math.max(index - 1, 0),
      Home: 0,
      End: buttons.length - 1,
    }[event.key];
    if (index < 0 || target === undefined) return;
    event.preventDefault();
    setStop(buttons[target]);
    buttons[target].focus();
  };
}
"""

_component = st.components.v2.component("km_pick_list", html=_HTML, css=_CSS, js=_JS)


def pick_list(
    rows: Sequence[PickRow],
    selected: str | None,
    *,
    key: str,
    label: str,
    height: int | str = 520,
    on_pick: Callable[[str], None] | None = None,
) -> str | None:
    """Rysuje listę i zwraca `id` wybranego wiersza.

    Cała lista to jeden element Streamlita. `selected` trzyma strona, najwygodniej
    zapisując je w `on_pick(id)`, który działa przed kolejnym przebiegiem:

        def choose(id): st.session_state["character_id"] = id
        pick_list(rows, st.session_state["character_id"], key="ch_list", label="Postacie", on_pick=choose)

    `height` to piksele albo wartość CSS, np. `"calc(100vh - 300px)"`. `label`
    opisuje listę czytnikom ekranu. Pustą listę obsługuje strona (`km.ui.empty_state`).
    Bez `on_pick` funkcja zwraca kliknięty wiersz tylko w przebiegu po kliknięciu,
    a potem znów `selected`.
    """
    ids = {row.id for row in rows}

    def picked() -> None:
        row_id = st.session_state[key].get("picked")
        if on_pick is not None and row_id in ids:
            on_pick(row_id)

    result = _component(
        key=key,
        data={
            "rows": [asdict(row) for row in rows],
            "selected": selected,
            "label": label,
            "height": f"{height}px" if isinstance(height, int) else height,
        },
        on_picked_change=picked,
    )
    return result.picked if result.picked in ids else selected

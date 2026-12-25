"""Półka z tomami: szerokość grzbietu pokazuje liczbę rozdziałów (komponent v2)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

import streamlit as st

from km.theme import COMMON, House, contrast_ratio, get_house
from km.ui import COMPONENT_CSS, plural_pl

FLAME = "#E8B23A"
MIN_CONTRAST = 4.5
MAX_LIGHTENING = 10  # procent bieli w najjaśniejszej okładce


def lighter(color: str) -> str:
    """Kolor rozjaśniony najwyżej tyle, żeby tytuł na okładce był czytelny."""
    channels = [int(color[i : i + 2], 16) for i in (1, 3, 5)]
    best = color
    for percent in range(1, MAX_LIGHTENING + 1):
        mixed = "#" + "".join(f"{round(value + (255 - value) * percent / 100):02X}" for value in channels)
        if contrast_ratio(COMMON["on_dark"], mixed) < MIN_CONTRAST:
            break
        best = mixed
    return best


def cover_colors(house: House) -> tuple[str, ...]:
    """Cztery odcienie okładek. `t` i jego rozjaśnienie nie stoją obok siebie."""
    return house.t, house.dd, lighter(house.t), house.d


def books(volumes: Sequence[Mapping], colors: Sequence[str]) -> list[dict]:
    """Dane grzbietów w kolejności tomów."""
    result = []
    for number, volume in enumerate(sorted(volumes, key=lambda volume: volume["id"])):
        chapters, words = volume["chapters"], volume["short_title"].split()
        noun = plural_pl(chapters, "rozdział", "rozdziały", "rozdziałów")
        result.append(
            {
                "id": volume["id"],
                "chapters": chapters,
                "lines": words if len(words) == 2 else [volume["short_title"]],
                "label": f"{volume['short_title']}, {chapters} {noun}",
                "color": colors[number % len(colors)],
            }
        )
    return result


_HTML = f"""
<div class="scroll">
  <div class="shelf">
    <div class="row">
      <div class="books" role="group" aria-label="Tomy"></div>
      <svg class="candle" width="40" height="128" viewBox="0 0 40 128" aria-hidden="true">
        <path d="M20 4c7 9 9 13 9 18a9 9 0 0 1-18 0c0-5 2-9 9-18z" fill="{FLAME}"/>
        <path d="M20 28v10" stroke="{COMMON['ink']}" stroke-width="2"/>
        <rect x="10" y="37" width="20" height="82" rx="3" fill="{COMMON['card']}" stroke="{COMMON['line']}" stroke-width="1.5"/>
        <path d="M2 116h36l-5 12H7z" fill="{COMMON['wood_dark']}"/>
      </svg>
      <svg class="vial" width="44" height="76" viewBox="0 0 44 76" aria-hidden="true">
        <path d="M10 48h24l5.5 16a8 8 0 0 1-7.5 10.5H12a8 8 0 0 1-7.5-10.5z" fill="var(--km-t)"/>
        <path d="M16 14v20L4.5 64a8 8 0 0 0 7.5 10.5h20a8 8 0 0 0 7.5-10.5L28 34V14"
          fill="none" stroke="{COMMON['ink2']}" stroke-width="1.8"/>
        <rect x="14" y="4" width="16" height="11" rx="2" fill="{COMMON['wood']}"/>
      </svg>
    </div>
    <div class="board"></div>
  </div>
</div>
"""

_CSS = COMPONENT_CSS + f"""
/* Zapas u góry i po bokach mieści wysuniętą książkę i obrys fokusu. */
.scroll {{ overflow-x: auto; margin: 0 -5px; padding: 12px 5px 14px; }}
.shelf {{ min-width: 720px; }}
.row {{ display: flex; align-items: flex-end; gap: 14px; padding: 0 14px; }}
.books {{ flex: 1; display: flex; gap: 5px; min-width: 0; }}
.candle, .vial {{ flex: none; }}
.vial {{ margin-left: -4px; }}
.book {{
  position: relative; min-width: 0; height: var(--ho-book-height, 250px); padding: 0; border: 0; border-radius: 5px 5px 0 0;
  display: flex; align-items: center; justify-content: center; color: var(--km-on-dark);
  transition: transform 150ms;
}}
.book:is(:hover, :focus-visible, [aria-pressed="true"]) {{ transform: translateY(-6px); }}
.book::before, .book::after {{
  content: ""; position: absolute; left: 0; right: 0; height: 5px;
  border: solid var(--km-a); border-width: 1px 0; opacity: .7;
}}
.book::before {{ top: 14px; }}
.book::after {{ bottom: 46px; }}
.title {{
  margin-bottom: 32px; writing-mode: vertical-rl; transform: rotate(180deg);
  font: 700 18px/1.15 Gelasio, serif; text-align: center; white-space: nowrap;
}}
.title span {{ display: block; }}
.chapters {{
  position: absolute; left: 0; right: 0; bottom: 12px; text-align: center;
  font: 700 20px/1.2 Gelasio, serif; color: var(--km-a);
}}
.board {{
  height: 12px; border-radius: 3px; background: linear-gradient({COMMON['wood']}, {COMMON['wood_dark']});
  box-shadow: 0 6px 8px -2px rgb(43 38 34 / .3);
}}
"""

_JS = """
const span = (className, text) => {
  const element = document.createElement('span');
  element.className = className;
  element.textContent = text;
  return element;
};

const buildBook = (book) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'book';
  button.dataset.id = book.id;
  button.setAttribute('aria-label', book.label);
  // Szerokości dzielą całą półkę w proporcji do liczby rozdziałów.
  button.style.flex = `${book.chapters} 1 0`;
  const title = span('title', '');
  title.append(...book.lines.map((line) => span('', line)));
  button.append(title, span('chapters', book.chapters));
  return button;
};

const EDGES = 'linear-gradient(90deg, rgb(0 0 0 / .38), transparent 24%, transparent 76%, rgb(0 0 0 / .38))';

export default function ({ data, parentElement, setTriggerValue }) {
  const shelf = parentElement.querySelector('.books');
  // Książki budujemy od nowa tylko po zmianie danych. Dzięki temu wybór nie gubi
  // fokusu, a książka płynnie wraca na miejsce.
  const signature = JSON.stringify(data.books.map(({ color, ...book }) => book));
  if (shelf.kmSignature !== signature) {
    shelf.replaceChildren(...data.books.map(buildBook));
    shelf.kmSignature = signature;
    shelf.kmStop = null;
  }

  const buttons = [...shelf.children];
  const setStop = (target) => {
    shelf.kmStop = target;
    buttons.forEach((button) => { button.tabIndex = button === target ? 0 : -1; });
  };
  buttons.forEach((button, i) => {
    const pressed = data.books[i].id === data.selected;
    button.style.background = `${EDGES}, ${data.books[i].color}`;
    button.setAttribute('aria-pressed', String(pressed));
    // Jeden przystanek tabulatora na całą półkę, dalej prowadzą strzałki.
    if (pressed && !shelf.kmStop) setStop(button);
  });
  if (!shelf.kmStop) setStop(buttons[0]);

  shelf.onclick = (event) => {
    const button = event.target.closest('button');
    if (!button) return;
    setStop(button);
    setTriggerValue('picked', Number(button.dataset.id));
  };
  shelf.onkeydown = (event) => {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    const target = buttons[buttons.indexOf(event.target.closest('button')) + step];
    if (!step) return;
    event.preventDefault();
    if (!target) return;
    setStop(target);
    target.focus();
  };
}
"""

_component = st.components.v2.component("km_bookshelf", html=_HTML, css=_CSS, js=_JS)


def bookshelf(volumes: Sequence[Mapping], selected: int | None, *, key: str, on_pick: Callable[[int], None]) -> None:
    """Rysuje półkę. `on_pick(id)` działa przed kolejnym przebiegiem, także dla wybranego już tomu."""
    ids = {volume["id"] for volume in volumes}

    def picked() -> None:
        volume_id = st.session_state[key].get("picked")
        if volume_id in ids:
            on_pick(volume_id)

    _component(
        key=key,
        data={"books": books(volumes, cover_colors(get_house())), "selected": selected},
        on_picked_change=picked,
    )

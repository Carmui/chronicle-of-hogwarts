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
                "noun": noun,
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
/* Szerokości dzielą całą półkę w proporcji do liczby rozdziałów. Otwarta książka ma stałą. */
.book {{
  --open: clamp(240px, 16.5vw, 316px);
  position: relative; flex: var(--chapters) 1 0px; min-width: 0; height: var(--ho-book-height, 250px);
  padding: 0; border: 0; border-radius: 5px 5px 0 0; background: none;
  transition: transform 150ms, flex-grow 300ms ease-out, flex-basis 300ms ease-out, margin 300ms ease-out;
}}
.book:is(:hover, :focus-visible) {{ transform: translateY(-6px); }}
.book[aria-pressed="true"] {{ flex: 0 0 var(--open); margin: 0 6px; transform: none; }}
.spine {{
  position: absolute; inset: 0; border-radius: inherit; color: var(--km-on-dark);
  display: flex; align-items: center; justify-content: center;
  background: linear-gradient(90deg, rgb(0 0 0 / .38), transparent 24%, transparent 76%, rgb(0 0 0 / .38)), var(--cover);
  transition: opacity 150ms;
}}
.spine::before, .spine::after {{
  content: ""; position: absolute; left: 0; right: 0; height: 5px;
  border: solid var(--km-a); border-width: 1px 0; opacity: .7;
}}
.spine::before {{ top: 14px; }}
.spine::after {{ bottom: 46px; }}
[aria-pressed="true"] .spine {{ opacity: 0; }}
.title {{
  margin-bottom: 32px; writing-mode: vertical-rl; transform: rotate(180deg);
  font: 700 18px/1.15 Gelasio, serif; text-align: center; white-space: nowrap;
}}
.title span {{ display: block; }}
.chapters {{
  position: absolute; left: 0; right: 0; bottom: 12px; text-align: center;
  font: 700 20px/1.2 Gelasio, serif; color: var(--km-a);
}}
/* Otwarta książka stoi na listwie i ma wysokość grzbietów. Kartki rozchylają się od środka. */
.open {{
  position: absolute; bottom: 0; left: 50%; width: var(--open); height: 100%; color: var(--km-ink2);
  transform: translateX(-50%) scaleX(.15); opacity: 0; visibility: hidden;
  transition: transform 300ms ease-out, opacity 150ms, visibility 0s 300ms;
}}
[aria-pressed="true"] .open {{
  transform: translateX(-50%); opacity: 1; visibility: visible;
  transition: transform 300ms ease-out, opacity 150ms;
}}
.open > svg {{ position: absolute; inset: 0; width: 100%; height: 100%; filter: drop-shadow(0 3px 5px rgb(43 38 34 / .35)); }}
.page {{
  position: absolute; top: 10%; bottom: 11%; width: 43%; display: flex; flex-direction: column;
  align-items: center; justify-content: center; font-size: 14px; line-height: 1.3; white-space: nowrap;
}}
.page.left {{ left: 4.5%; }}
.page.right {{ right: 4.5%; gap: 8px; }}
.number {{ font: 700 clamp(52px, 3.5vw, 68px)/1.05 Gelasio, serif; font-variant-numeric: lining-nums; color: var(--km-t); }}
.name {{ font: 700 clamp(15.5px, 1.06vw, 20px)/1.2 Gelasio, serif; color: var(--km-t); }}
.name span {{ display: block; }}
/* Krzyżyk tylko pokazuje, że kliknięcie zamyka książkę. Przyciskiem jest cała książka. */
.close {{
  position: absolute; top: -6px; right: -8px; width: 32px; height: 32px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center; color: var(--km-on-dark);
  background: var(--km-t); border: 2px solid var(--km-card); box-shadow: 0 2px 5px rgb(43 38 34 / .4);
  transition: background-color 150ms;
}}
.book:hover .close {{ background: var(--km-d); }}
.close svg {{ width: 12px; height: 12px; }}
@media (max-width: 1599px) {{
  .books:has([aria-pressed="true"]) .title {{ font-size: 14px; }}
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

// Oprawa w kolorze grzbietu, blok kartek, dwie strony i cień w zgięciu.
const pages = (id) => `<svg viewBox="0 0 316 210" preserveAspectRatio="none">
  <defs><linearGradient id="fold-${id}">
    <stop offset="0" stop-color="#2B2622" stop-opacity="0"/><stop offset=".5" stop-color="#2B2622" stop-opacity=".26"/>
    <stop offset="1" stop-color="#2B2622" stop-opacity="0"/>
  </linearGradient></defs>
  <path d="M5 9H311Q316 9 316 14V205Q316 210 311 210H5Q0 210 0 205V14Q0 9 5 9Z" style="fill: var(--cover)"/>
  <path d="M7 8Q95 -3 158 15Q221 -3 309 8V203Q221 192 158 207Q95 192 7 203Z" fill="#D9CBA8"/>
  <path d="M10 6Q95 -5 158 13Q221 -5 306 6V200Q221 189 158 204Q95 189 10 200Z" fill="#F1E8D3"/>
  <path d="M13 4Q95 -7 158 11Q221 -7 303 4V197Q221 186 158 201Q95 186 13 197Z" style="fill: var(--km-card)"/>
  <path d="M136 5Q147 7 158 11Q169 7 180 5V195Q169 197 158 201Q147 197 136 195Z" fill="url(#fold-${id})"/>
</svg>`;

const CROSS = '<svg viewBox="0 0 12 12"><path d="M1.5 1.5l9 9M10.5 1.5l-9 9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';

const buildOpen = (book) => {
  const open = span('open', '');
  const left = span('page left', '');
  const right = span('page right', '');
  const name = span('name', '');
  open.innerHTML = pages(Number(book.id));
  name.append(...book.lines.map((line) => span('', line)));
  const close = span('close', '');
  close.innerHTML = CROSS;
  left.append(span('', 'Tom'), span('number', book.id));
  right.append(name, span('', `${book.chapters} ${book.noun}`));
  open.append(left, right, close);
  return open;
};

const buildBook = (book) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'book';
  button.dataset.id = book.id;
  button.setAttribute('aria-label', book.label);
  button.style.setProperty('--chapters', book.chapters);
  const spine = span('spine', '');
  const title = span('title', '');
  title.append(...book.lines.map((line) => span('', line)));
  spine.append(title, span('chapters', book.chapters));
  button.append(spine, buildOpen(book));
  return button;
};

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
    button.style.setProperty('--cover', data.books[i].color);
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

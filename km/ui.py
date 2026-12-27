"""Elementy wspólne stron oraz pomocnicze funkcje tekstu.

Kontrolki (`filter_pills`, `volume_book`, `empty_state`) nie trzymają własnego
stanu. Dostają bieżącą wartość, a zmianę oddają w callbacku, w którym strona
zapisuje ją do `st.session_state`. Parametr `key` zaczynaj prefiksem strony,
np. `ch_house`.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from html import escape
from typing import Any, Literal
from urllib.parse import quote

import streamlit as st

from km import theme
from km.data import load_volumes

# --- Funkcje tekstu, bez Streamlita -----------------------------------------

_ALPHABET = {letter: rank for rank, letter in enumerate("aąbcćdeęfghijklłmnńoópqrsśtuvwxyzźż")}


def _strip_marks(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.replace("ł", "l").replace("Ł", "L"))
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def sort_key_pl(text: str) -> tuple:
    """Klucz sortowania z polskimi literami: `sorted(names, key=sort_key_pl)`.

    Spacje, cyfry i znaki przestankowe są przed literami, a obce litery
    ze znakami (np. „é”) stoją przy swojej literze podstawowej.
    """
    ranks = []
    for char in unicodedata.normalize("NFC", text).casefold():
        letter = char if char in _ALPHABET else _strip_marks(char)
        ranks.append((1, _ALPHABET[letter]) if letter in _ALPHABET else (0, ord(char)))
    return tuple(ranks), text


def normalize(text: str) -> str:
    """Tekst do porównań w wyszukiwarce: `normalize(query) in normalize(name)`.

    Bez wielkości liter, polskich znaków i zbędnych odstępów: „Łódź” → „lodz”.
    """
    return " ".join(_strip_marks(text).casefold().split())


def plural(n: int, one: str, many: str) -> str:
    """Sama forma rzeczownika, bez liczby: `f"{n} {plural(n, 'place', 'places')}"`."""
    return one if n == 1 else many


def title_lines(title: str) -> list[str]:
    """Tytuł tomu w dwóch możliwie równych wierszach, np. „Order of” i „the Phoenix”."""
    words = title.split()
    splits = [[" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))]
    return min(splits, key=lambda lines: max(map(len, lines)), default=[title])


# --- HTML do st.html i do komponentów v2 ------------------------------------


def icon(name: str, size: int = 24, color: str = "currentColor") -> str:
    """HTML ikony z `static/icons/` jako tekst do wstawienia w `st.html` albo w komponencie.

    `color` to kolor CSS, np. `var(--km-a)`. Ikona jest ukryta dla czytników
    ekranu, więc znaczenie musi nieść tekst obok albo `aria-label` przycisku.
    """
    if not re.fullmatch(r"[a-z-]+", name):
        raise ValueError(f"Niepoprawna nazwa ikony: {name!r}")
    mask = f"url('app/static/icons/{name}.svg') center/contain no-repeat"
    return (
        f'<span aria-hidden="true" style="display:inline-block;flex:none;width:{size}px;height:{size}px;'
        f'background:{escape(color)};-webkit-mask:{mask};mask:{mask}"></span>'
    )


def source_url(source: str, prefix: str) -> str | None:
    """Pierwszy adres z pola `source`, który zaczyna się od `prefix`. Kilka źródeł rozdziela ` ; `."""
    return next((part for part in source.split(" ; ") if part.startswith(prefix)), None)


def volume_squares(volumes: Collection[int]) -> str:
    """HTML siedmiu kwadratów „Appears in books” do `st.html` albo do komponentu v2.

    Nagłówek nad kwadratami dodaje strona.
    """
    squares = []
    for number in range(1, 8):
        present = number in volumes
        label = f"Book {number}: {'appears' if present else 'does not appear'}"
        squares.append(
            f'<span role="img" aria-label="{label}" style="display:inline-flex;align-items:center;'
            "justify-content:center;box-sizing:border-box;width:36px;height:36px;border-radius:8px;"
            "background:var(--km-card);border:1px solid var(--km-line);color:var(--km-ink);"
            f'font:600 15px Inter,sans-serif;opacity:{1 if present else 0.3}">{number}</span>'
        )
    return f'<div style="display:flex;flex-wrap:wrap;gap:6px">{"".join(squares)}</div>'


# --- Elementy stron ---------------------------------------------------------


def page_header(title: str, subtitle: str = "") -> None:
    """H1 i opcjonalne zdanie opisu. `**tekst**` w opisie daje pogrubienie w kolorze motywu."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escape(subtitle))
    description = f"<p>{text}</p>" if text else ""
    st.html(f'<div class="km-page-header"><h1>{escape(title)}</h1>{description}</div>')


def sample_text(meta: dict, detail: str = "") -> str:
    """Tekst podpisu pod wykresem, pusty, gdy nie ma czego podpisać.

    „Sample data” pojawia się tylko przy `is_sample: true`, a `detail` zawsze:
    `sample_text(meta, "a full vial is 500 points")`. W komponencie v2 przekaż ten
    tekst w `data` i wstaw do elementu z klasą `km-sample` z `COMPONENT_CSS`.
    """
    if meta.get("is_sample"):
        return f"Sample data, {detail}" if detail else "Sample data"
    return detail[:1].upper() + detail[1:]


def sample_note(meta: dict, detail: str = "") -> None:
    """Rysuje na stronie podpis z `sample_text()`. Pustego nie rysuje."""
    if text := sample_text(meta, detail):
        st.html(f'<p class="km-sample">{escape(text)}</p>')


@dataclass(frozen=True)
class Pill:
    """Jedna pigułka filtra. `house` dodaje kropkę w kolorze danych tego domu."""

    value: Any
    label: str
    house: str | None = None


def filter_pills(
    key: str,
    options: Sequence[Pill],
    selected: Any,
    on_select: Callable[[Any], None],
    align: Literal["left", "center", "right"] = "left",
) -> None:
    """Rząd pigułek filtra, z których jedna jest aktywna.

    `on_select(value)` działa jako callback, czyli przed kolejnym przebiegiem:

        def choose(value): st.session_state["character_house_filter"] = value
        filter_pills("ch_house", [Pill(None, "Wszystkie domy"), ...], current, choose)

    `align="right"` dosuwa rząd do prawej krawędzi kolumny, w której stoi.
    Klucz przycisku to `km_pill_<key>_<value>` (`None` → `all`), dla pigułki
    z kropką z końcówką `_dot_<dom>`.
    """
    with st.container(key=f"km_pills_{key}", horizontal=True, horizontal_alignment=align):
        for option in options:
            name = "all" if option.value is None else option.value
            dot = f"_dot_{option.house}" if option.house else ""
            st.button(
                option.label,
                key=f"km_pill_{key}_{name}{dot}",
                type="primary" if option.value == selected else "secondary",
                on_click=on_select,
                args=(option.value,),
            )


def empty_state(key: str, text: str, button: str | None = None, on_click: Callable[[], None] | None = None) -> None:
    """Pusty stan: jedno zdanie i opcjonalny przycisk o kluczu `km_reset_<key>`."""
    with st.container(key=f"km_empty_{key}"):
        st.html(f'<p class="km-empty">{escape(text)}</p>')
        if button:
            st.button(button, key=f"km_reset_{key}", on_click=on_click)


# --- Filtr tomu -------------------------------------------------------------

# Oprawa, blok kartek, dwie strony i cień w zgięciu. `st.html` usuwa znaczniki SVG, więc rysunek jest tłem.
_BOOK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 316 210" preserveAspectRatio="none">
<defs><linearGradient id="f"><stop offset="0" stop-color="#2B2622" stop-opacity="0"/>
<stop offset=".5" stop-color="#2B2622" stop-opacity=".26"/><stop offset="1" stop-color="#2B2622" stop-opacity="0"/></linearGradient></defs>
<path d="M4 12H312Q316 12 316 18V204Q316 210 312 210H4Q0 210 0 204V18Q0 12 4 12Z" fill="{cover}"/>
<path d="M6 8Q95 -3 158 15Q221 -3 310 8V202Q221 191 158 206Q95 191 6 202Z" fill="#E6DAC0"/>
<path d="M9 5Q95 -5 158 12Q221 -5 307 5V197Q221 186 158 201Q95 186 9 197Z" fill="{card}"/>
<path d="M138 7Q148 9 158 12Q168 9 178 7V195Q168 197 158 201Q148 197 138 195Z" fill="url(#f)"/></svg>"""

# `KEY` to prefiks strony. Miejsce książki ustawia strona selektorem `.st-key-<prefiks>_top .st-key-<prefiks>_volume`.
_VOLUME_CSS = """
.st-key-KEY_volume { width: 204px; height: 84px; gap: 0; position: relative; }
.st-key-KEY_volume .book { position: relative; width: 100%; height: 84px; color: var(--km-ink2); white-space: nowrap;
  background: center / 100% 100% no-repeat; filter: drop-shadow(0 3px 4px rgb(43 38 34 / .3));
}
.st-key-KEY_volume .page {
  position: absolute; top: 8px; bottom: 10px; width: 46%; display: flex; flex-direction: column;
  align-items: center; justify-content: center; text-align: center; font: 500 12.5px/1.1 Inter, sans-serif;
}
.st-key-KEY_volume .page:first-of-type { left: 3%; }
.st-key-KEY_volume .page:last-of-type { right: 3%; }
.st-key-KEY_volume .number { font: 700 34px/1 Gelasio, serif; font-variant-numeric: lining-nums; color: var(--km-t); }
.st-key-KEY_volume .name { font: 700 12.5px/1.2 Gelasio, serif; color: var(--km-t); }
.st-key-KEY_volume .close {
  position: absolute; top: -7px; right: -9px; width: 26px; height: 26px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center; color: var(--km-on-dark);
  background: var(--km-t); border: 2px solid var(--km-card); box-shadow: 0 2px 4px rgb(43 38 34 / .35);
}
.st-key-KEY_volume:hover .close { background: var(--km-d); }
/* Przezroczysty przycisk zajmuje całą książkę razem z wystającym krzyżykiem. */
.st-key-KEY_close_volume, .st-key-KEY_close_volume * { position: absolute; inset: 0; width: 100% !important; height: 100%; }
.st-key-KEY_volume .st-key-KEY_close_volume { inset: -7px -9px 0 0; width: auto !important; max-width: none; height: auto; }
/* Także pod kursorem i po kliknięciu, bo tło przycisku zakryłoby książkę. */
.st-key-KEY_close_volume button:is(*, :hover, :focus, :active) {
  min-height: 0; padding: 0; background: none !important; border: 0 !important; box-shadow: none !important;
}
.st-key-KEY_close_volume button * { color: transparent !important; overflow: hidden; }
"""


def volume_book(key: str, volume: int, on_close: Callable[[], None]) -> None:
    """Filtr tomu jako mała otwarta książka. Kliknięcie ją zamyka, czyli woła `on_close()`.

    Wołaj tylko przy wybranym tomie. `key` to prefiks strony: kontener ma klucz
    `<key>_volume`, a przycisk `<key>_close_volume`.
    """
    title = next(v["short_title"] for v in load_volumes()[0] if v["id"] == volume)
    image = quote(_BOOK_SVG.format(cover=theme.get_house().dd, card=theme.COMMON["card"]))
    name = "<br>".join(escape(line) for line in title_lines(title))
    st.html(f"<style>{_VOLUME_CSS.replace('KEY', key)}</style>")
    with st.container(key=f"{key}_volume"):
        st.html(
            f"""<div class="book" aria-hidden="true" style="background-image: url('data:image/svg+xml,{image}')">
            <div class="page"><span>Book</span><span class="number">{volume}</span></div>
            <div class="page"><span class="name">{name}</span></div>
            <span class="close">{icon("close", 14)}</span></div>"""
        )
        st.button(f"Close {title}", key=f"{key}_close_volume", on_click=on_close)


# --- Komponenty v2 ----------------------------------------------------------

COMPONENT_CSS = """
:host { font-family: Inter, sans-serif; font-size: 15px; color: var(--km-ink); }
*, *::before, *::after { box-sizing: border-box; }
button { font: inherit; color: inherit; cursor: pointer; }
:is(button, a, [tabindex]):focus-visible { outline: 2px solid var(--km-t); outline-offset: 2px; }
.km-button {
  min-height: 40px; padding: 8px 18px; border-radius: 10px; font-weight: 500;
  background: var(--km-card); border: 1px solid var(--km-line); color: var(--km-ink);
  transition: background-color 150ms, border-color 150ms;
}
.km-button:hover { border-color: var(--km-t); }
.km-button.primary { background: var(--km-t); border-color: var(--km-t); color: #FFFFFF; }
.km-button.primary:hover { background: var(--km-d); border-color: var(--km-d); }
.km-button:disabled { opacity: .5; cursor: not-allowed; }
.km-row {
  display: flex; align-items: center; gap: 12px; width: 100%; padding: 9px 10px; text-align: left;
  background: transparent; border: 2px solid transparent; border-radius: 12px;
}
.km-row:hover { background: var(--km-card); }
.km-row[aria-current="true"] { background: var(--km-card); border-color: var(--km-t); }
.km-sr {
  position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
""" + theme.SAMPLE_CSS
"""Style wspólne komponentów v2: `component(name, css=COMPONENT_CSS + CSS, ...)`.

Klasy: `km-button` (z `primary`), `km-row` (wybrany wiersz ma `aria-current="true"`),
`km-sample` (podpis pod wykresem) i `km-sr` (tekst tylko dla czytników ekranu). Fokus i ograniczenie ruchu działają same.
"""

# Skrypt nagłówka i pigułek. Uzupełnia to, czego nie dają st.button i st.page_link:
# atrybuty ARIA, fokus po zmianie wyboru, odnośnik do treści i `?house=` po „Wstecz”.
_ARIA_JS = """
// Ostatnio używany link menu, przycisk domu albo pigułka: { element, find }.
let focused = null;
// Sprzątanie po poprzednim wywołaniu. Przy zmianie danych Streamlit go nie uruchamia.
let cleanup = null;

export default function ({ data }) {
  cleanup?.();
  const choices = `${data.house} button, ${data.pill} button`;
  const set = (element, name, value) => {
    if (element.getAttribute(name) !== value) element.setAttribute(name, value);
  };

  // Na wąskim oknie menu się przewija. Pokazuje cały link razem z obrysem fokusu (4 px).
  const reveal = (link) => {
    const menu = link.closest(data.menu);
    const [box, item] = [menu.getBoundingClientRect(), link.getBoundingClientRect()];
    const left = item.left - 4 - box.left;
    const right = item.right + 4 - box.right;
    if (left < 0) menu.scrollLeft += left;
    else if (right > 0) menu.scrollLeft += Math.min(left, right);
  };

  // Aktywny przycisk ma typ „primary”.
  const syncAria = () => {
    document.querySelectorAll(`${data.house} button`).forEach((button) => {
      set(button, 'aria-label', `Theme: ${button.textContent.trim()}`);
      set(button, 'aria-pressed', String(button.matches(data.primary)));
    });
    document.querySelectorAll(`${data.pill} button`).forEach((button) => {
      set(button, 'aria-pressed', String(button.matches(data.primary)));
    });
    // Wbudowany odnośnik Streamlita ma tekst po angielsku.
    document.querySelectorAll(data.skip).forEach((link) => set(link, 'aria-label', data.skipLabel));
    document.querySelectorAll(`${data.menu} a`).forEach((link) => {
      if (!link.closest(data.active)) {
        link.removeAttribute('aria-current');
        link.kmShown = false;
        return;
      }
      set(link, 'aria-current', 'page');
      if (!link.kmShown) reveal(link);
      link.kmShown = true;
    });
  };

  // Zmiana typu przycisku albo aktywnej strony tworzy element od nowa i gubi fokus.
  // Oddajemy go następcy.
  const keepFocus = () => {
    if (!focused || focused.element.isConnected) return;
    const next = focused.find();
    focused = null;
    if (next && document.activeElement === document.body) next.focus({ preventScroll: true });
  };
  const onFocusIn = ({ target }) => {
    const link = target.closest(`${data.menu} a`);
    if (link) {
      reveal(link);
      const title = link.textContent;
      const find = () => [...document.querySelectorAll(`${data.menu} a`)].find((a) => a.textContent === title);
      focused = { element: link, find };
      return;
    }
    const button = target.closest(choices);
    const key = button && [...button.closest(`${data.house}, ${data.pill}`).classList]
      .find((name) => name.startsWith(data.keyClass));
    const find = () => document.querySelector(`.${CSS.escape(key)} button`);
    focused = button ? { element: button, find } : null;
  };
  const onFocusOut = ({ target }) => setTimeout(() => {
    // Użytkownik sam opuścił element, który nadal istnieje.
    if (focused?.element === target && target.isConnected && document.activeElement !== target) focused = null;
  });

  // Wbudowany odnośnik prowadzi do elementu, w którym jest też nagłówek.
  const onClick = (event) => {
    const content = event.target.closest(data.skip) && document.querySelector(data.content);
    if (!content) return;
    event.preventDefault();
    event.stopPropagation();
    content.tabIndex = -1;
    content.focus();
  };

  // „Wstecz” przywraca stary adres, a motyw sesji zostaje. replaceState poprawia
  // adres bez nowego wpisu w historii, więc odświeżenie nie zmienia motywu.
  const syncAddress = () => {
    const url = new URL(location.href);
    if (url.searchParams.get('house') === data.current) return;
    url.searchParams.set('house', data.current);
    history.replaceState(history.state, '', url);
  };

  const sync = () => { syncAria(); keepFocus(); };
  sync();
  syncAddress();
  const observer = new MutationObserver(sync);
  observer.observe(document.querySelector(data.app), {
    subtree: true, childList: true, attributes: true, attributeFilter: ['class'],
  });
  document.addEventListener('focusin', onFocusIn);
  document.addEventListener('focusout', onFocusOut);
  document.addEventListener('click', onClick, true);
  window.addEventListener('popstate', syncAddress);
  const stop = () => {
    observer.disconnect();
    document.removeEventListener('focusin', onFocusIn);
    document.removeEventListener('focusout', onFocusOut);
    document.removeEventListener('click', onClick, true);
    window.removeEventListener('popstate', syncAddress);
  };
  cleanup = stop;
  return stop;
}
"""

_aria = st.components.v2.component("km_aria", js=_ARIA_JS)


def sync_aria(page: str = "") -> None:
    """Dostępność nagłówka i pigułek oraz zgodność `?house=` z motywem. Woła ją raz `app.py`.

    `page` to `url_path` bieżącej strony. Jego zmiana uruchamia skrypt od nowa, więc
    adres jest sprawdzany także po przejściu na inną stronę.
    """
    with st.container(key="km_a11y"):
        _aria(
            key="km_aria",
            data={
                "app": theme.SEL_APP,
                "content": theme.SEL_PAGE,
                "current": theme.get_house().key,
                "page": page,
                "keyClass": theme.KEY_CLASS,
                "house": theme.SEL_HOUSE_BUTTON,
                "pill": theme.SEL_PILL,
                "menu": theme.SEL_MENU,
                "active": theme.SEL_NAV_ACTIVE,
                "primary": theme.SEL_PRIMARY,
                "skip": theme.SEL_SKIP,
                "skipLabel": theme.SKIP_LABEL,
            },
        )

"""Karta kolekcjonerska postaci (HTML w `st.html`)."""

from __future__ import annotations

from collections.abc import Mapping
from html import escape

import streamlit as st

from km.theme import HOUSES
from km.ui import source_url, volume_squares

ROWS = (
    ("alias", "Also known as"),
    ("born", "Born"),
    ("died", "Died"),
    ("ancestry", "Ancestry"),
    ("occupation", "Occupation"),
    ("quidditch", "Quidditch"),
    ("groups", "Member of"),
    ("patronus", "Patronus"),
    ("animagus", "Animagus"),
    ("boggart", "Boggart"),
    ("looks", "Appearance"),
    ("wand", "Wand"),
    ("wand_core", "Core"),
)

WIKI = "https://harrypotter.fandom.com/"  # źródło danych na karcie; relacje w sieci mają osobne źródła

FEW_ROWS = 5  # do tylu wierszy portret jest duży i stoi nad nazwiskiem

# Karta stoi w kontenerze o kluczu `ch_card`. Przy długim opisie portret jest obok nazwiska, żeby karta zmieściła się w oknie.
_CSS = """
.ch-card {
  position: relative; display: flex; flex-direction: column; height: var(--ch-card-height, auto); padding: 26px; border-radius: 20px; color: var(--km-on-dark);
  background: linear-gradient(var(--km-d), var(--km-dd));
}
.ch-card::before {
  content: ""; position: absolute; inset: 10px; border: 2px solid var(--km-a); border-radius: 12px; pointer-events: none;
}
.ch-head { display: flex; align-items: center; gap: 16px; }
.ch-portrait {
  flex: none; display: flex; align-items: center; justify-content: center; width: 96px; height: 96px;
  border-radius: 48px 48px 10px 10px; background: color-mix(in srgb, var(--km-t) 55%, var(--km-dd));
  font: 700 36px Gelasio, serif;
}
/* Duży portret rośnie i zajmuje miejsce, którego nie potrzebują wiersze. */
.ch-few .ch-head { flex: 1 0 auto; flex-direction: column; max-height: 390px; text-align: center; }
.ch-few .ch-portrait {
  flex: 1 0 176px; width: 200px; height: auto; max-height: 290px; border-radius: 100px 100px 12px 12px; font-size: 64px;
}
.st-key-ch_card .ch-card h2 { font-size: 24px; line-height: 1.2; color: var(--km-on-dark); }
.st-key-ch_card .ch-card p { margin: 4px 0 0; font-size: 16px; }
/* Wiersze rosną z kartą, ale najwyżej do 50 px. Tomy stoją zawsze na dole. */
.st-key-ch_card .ch-card dl {
  flex: 0 1 calc(var(--rows) * 50px); display: flex; flex-direction: column; margin: 10px 0 0; padding: 0;
}
.ch-card dl > div {
  flex: 1 0 auto; display: flex; align-items: center; justify-content: space-between; gap: 14px; padding: 4px 0; line-height: 1.35;
  border-bottom: 1px solid color-mix(in srgb, var(--km-on-dark) 25%, transparent);
}
.st-key-ch_card .ch-card :is(dt, dd) { margin: 0; padding: 0; font-size: 15px; font-weight: 400; }
.ch-card dt { flex: none; }
.st-key-ch_card .ch-card dd { font-weight: 600; text-align: right; }
.st-key-ch_card .ch-card h3 { margin: auto 0 8px; padding-top: 14px; font: 600 15px/1.3 Inter, sans-serif; color: var(--km-on-dark); }
.st-key-ch_card .ch-card .ch-source { margin-top: 10px; font-size: 12.5px; line-height: 1.4; }
.st-key-ch_card .ch-source a { color: var(--km-on-dark); text-decoration: underline; }
.st-key-ch_card .ch-source a:focus-visible { outline-color: var(--km-on-dark) !important; }
"""


def _source_html(source: str) -> str:
    """Podpis z odnośnikiem do strony tej osoby w wiki. Rekord z innym źródłem go nie ma."""
    url = source_url(source, WIKI)
    if not url:
        return ""
    return f'<p class="ch-source">Source: <a href="{escape(url)}" target="_blank" rel="noopener">Harry Potter Wiki (Fandom)</a></p>'


def card_html(character: Mapping) -> str:
    """HTML karty. Wiersze i podpis bez wartości są pominięte."""
    house = HOUSES.get(character["house"])
    origin = house.name if house else character["affiliation"]
    subtitle = f"<p>{escape(origin)}</p>" if origin else ""
    filled = [(label, character[field]) for field, label in ROWS if character[field]]
    rows = "".join(f"<div><dt>{label}</dt><dd>{escape(value)}</dd></div>" for label, value in filled)
    return (
        f'<div class="ch-card{" ch-few" if len(filled) <= FEW_ROWS else ""}"><div class="ch-head">'
        f'<div class="ch-portrait" aria-hidden="true">{escape(character["initials"])}</div>'
        f'<div><h2>{escape(character["name"])}</h2>{subtitle}</div></div>'
        f"{f'<dl style="--rows:{len(filled)}">{rows}</dl>' if rows else ''}"
        f"<h3>Appears in books</h3>{volume_squares(character['volumes'])}{_source_html(character['source'])}</div>"
    )


def character_card(character: Mapping) -> None:
    """Rysuje kartę rekordu z `load_characters()`."""
    with st.container(key="ch_card"):
        st.html(f"<style>{_CSS}</style>{card_html(character)}")

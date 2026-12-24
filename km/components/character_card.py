"""Karta kolekcjonerska postaci (HTML w `st.html`)."""

from __future__ import annotations

from collections.abc import Mapping
from html import escape

import streamlit as st

from km.theme import HOUSES
from km.ui import volume_squares

ROWS = (
    ("alias", "Znany też jako"),
    ("born", "Urodziny"),
    ("died", "Śmierć"),
    ("ancestry", "Pochodzenie"),
    ("occupation", "Zajęcie"),
    ("quidditch", "Quidditch"),
    ("groups", "Należy do"),
    ("patronus", "Patronus"),
    ("animagus", "Animag"),
    ("boggart", "Bogin"),
    ("looks", "Wygląd"),
    ("wand", "Różdżka"),
    ("wand_core", "Rdzeń"),
)

# Karta stoi w kontenerze o kluczu `ch_card`. W szerokiej kolumnie portret jest obok danych.
_CSS = """
.st-key-ch_card { container-type: inline-size; }
.ch-card {
  position: relative; padding: 34px; border-radius: 20px; color: var(--km-on-dark);
  background: linear-gradient(var(--km-d), var(--km-dd));
}
.ch-card::before {
  content: ""; position: absolute; inset: 12px; border: 2px solid var(--km-a); border-radius: 10px; pointer-events: none;
}
.ch-portrait {
  display: flex; align-items: center; justify-content: center; width: 176px; height: 176px; margin: 0 auto 20px;
  border-radius: 88px 88px 12px 12px; background: color-mix(in srgb, var(--km-t) 55%, var(--km-dd));
  font: 700 64px Gelasio, serif;
}
.st-key-ch_card .ch-card h2 { font-size: 27px; color: var(--km-on-dark); text-align: center; }
.st-key-ch_card .ch-card p { margin: 4px 0 0; font-size: 16px; text-align: center; }
.st-key-ch_card .ch-card dl { margin: 20px 0 0; padding: 0; }
.ch-card dl > div {
  display: flex; justify-content: space-between; gap: 16px; padding: 9px 0; font-size: 15px; line-height: 1.4;
  border-bottom: 1px solid color-mix(in srgb, var(--km-on-dark) 25%, transparent);
}
.st-key-ch_card .ch-card :is(dt, dd) { margin: 0; padding: 0; font-size: 15px; font-weight: 400; }
.st-key-ch_card .ch-card dd { font-weight: 600; text-align: right; }
.st-key-ch_card .ch-card h3 { margin: 22px 0 10px; font: 600 15px Inter, sans-serif; color: var(--km-on-dark); }
@container (min-width: 600px) {
  .ch-card { display: flex; align-items: flex-start; gap: 36px; padding: 40px; }
  .ch-portrait { flex: none; margin: 0; }
  .ch-details { flex: 1; min-width: 0; }
  .st-key-ch_card .ch-card :is(h2, p) { text-align: left; }
}
"""


def card_html(character: Mapping) -> str:
    """HTML karty. Wiersze i podpis bez wartości są pominięte."""
    house = HOUSES.get(character["house"])
    origin = house.name if house else character["affiliation"]
    subtitle = f"<p>{escape(origin)}</p>" if origin else ""
    rows = "".join(
        f"<div><dt>{label}</dt><dd>{escape(character[field])}</dd></div>" for field, label in ROWS if character[field]
    )
    return (
        '<div class="ch-card">'
        f'<div class="ch-portrait" aria-hidden="true">{escape(character["initials"])}</div>'
        f'<div class="ch-details"><h2>{escape(character["name"])}</h2>{subtitle}'
        f"{f'<dl>{rows}</dl>' if rows else ''}"
        f"<h3>Występuje w tomach</h3>{volume_squares(character['volumes'])}</div></div>"
    )


def character_card(character: Mapping) -> None:
    """Rysuje kartę rekordu z `load_characters()`."""
    with st.container(key="ch_card"):
        st.html(f"<style>{_CSS}</style>{card_html(character)}")

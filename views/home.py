"""Strona główna."""

from km.data import load_characters, load_places, load_potions, load_spells
from km.ui import page_header, plural_pl

people = len(load_characters()[0])
magic = len(load_spells()[0]) + len(load_potions()[0])
places = len(load_places()[0])

page_header(
    "Co dziś otwieramy?",
    f"**{people}** {plural_pl(people, 'postać', 'postacie', 'postaci')}, "
    f"**{magic}** {plural_pl(magic, 'zaklęcie i eliksir', 'zaklęcia i eliksiry', 'zaklęć i eliksirów')}, "
    f"**{places}** {plural_pl(places, 'miejsce', 'miejsca', 'miejsc')} na mapie",
)

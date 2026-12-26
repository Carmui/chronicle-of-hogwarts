# Chronicle of Hogwarts

Fanowski dashboard o świecie Harry'ego Pottera w Streamlicie. Cały interfejs, adresy stron i dane są po angielsku, a specyfikacje, raporty i komentarze po polsku.

## Zanim zaczniesz

- **Przed każdą pracą nad kodem lub danymi przeczytaj `spec/zasady.md`.** Potem specyfikację swojego zadania (`spec/01`–`06`) i `spec/dane.md`, jeśli dotykasz danych.
- Jedynym źródłem wymagań jest `spec/`. Folder `DOCS/` jest poza projektem: nie czytaj go, nie odwołuj się do niego i nie kopiuj z niego plików.

## Środowisko

- Python: `.venv\Scripts\python.exe` (Windows, PowerShell).
- Uruchomienie: `.venv\Scripts\streamlit.exe run app.py` (agenci dodają `--server.port <Port> --server.headless true` z portem z polecenia orkiestratora)
- Testy: `.venv\Scripts\python.exe -m pytest`
- Zrzuty: `.venv\Scripts\python.exe tools\screenshot.py --page <strona> --house all --width all --out raporty\zrzuty\<agent>-<zadanie>-<runda>`
- Zależności są przypięte. Nie dodawaj nowych bez zgody właściciela projektu.

## Praca agentów

- Zmieniasz tylko pliki z sekcji **Pliki** swojej specyfikacji. Potrzebę zmiany w innym pliku opisujesz w raporcie, nie edytujesz go.
- Zadanie kończy raport `raporty/<agent>-<zadanie>-<runda>.md`, np. `raporty/km-page-builder-03-r0.md` (zawartość: `spec/zasady.md` §12).
- `km-data-curator` nie zmienia `data/`: zapisuje propozycje w `raporty/`. Do `data/*.json` wprowadza je orkiestrator i tylko te pozycje, które właściciel projektu zaakceptował.
- Nie commitujesz i nie pushujesz. Robi to orkiestrator po akceptacji właściciela.

## Własność plików

| Etap | Pliki |
|---|---|
| 01 Fundament | `app.py`, `km/theme.py`, `km/data.py`, `km/ui.py`, `km/geo.py`, `km/components/pick_list.py`, `.streamlit/`, `static/icons/`, `data/geo/`, `tools/`, `tests/conftest.py` |
| 02 Strona główna | `views/home.py`, `km/components/{bookshelf,drawers,house_vials,envelope,mini_map}.py`, `data/{volumes,houses}.json` |
| 03 Postacie | `views/characters.py`, `km/components/{relation_graph,character_card}.py`, `data/{characters,relations}.json` |
| 04 Zaklęcia | `views/spells.py`, `km/components/{spellbook,potion_shelf}.py`, `data/{spells,potions}.json` |
| 05 Mapa | `views/map.py`, `km/components/parchment_map.py`, `data/places.json` |
| 06 Quiz | `views/quiz.py`, `km/quiz_logic.py`, `km/components/answer_cards.py`, `data/quiz.json` |

Etap 01 tworzy też szkielety `views/*.py` i zalążki `data/*.json`. Po jego zakończeniu przechodzą one na własność etapów 02–06 według tabeli. Fonty w `static/fonts/` dostarcza orkiestrator i nikt ich nie zmienia.

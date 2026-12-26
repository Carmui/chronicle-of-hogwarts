# km-reviewer, zadanie strony, runda r0

Zakres: `0205d13..7c0f113`, strony 02–06.

## Status

`gotowe z uwagami`: kod jest dobry, bez uwag blokujących. Jest 1 uwaga ważna (testy) i 5 drobnych.

### Testy

Wszystkie testy: **659 passed**, 0 failed, 0 pominiętych. Uruchomione w trzech równoległych procesach z `-p no:cacheprovider`. Nic nie trzeba było powtarzać.

| Grupa | Wynik |
|---|---|
| `test_home`, `test_geo`, `test_ui` | 94 passed, 97 s |
| `test_quiz`, `test_map` | 125 passed, 150 s |
| `test_characters`, `test_theme`, `test_data`, `test_app`, `test_spells` | 440 passed, 211 s |

### Aplikacja

- Port 8608: konsola serwera bez błędów i ostrzeżeń. Mój proces jest zamknięty.
- Przeglądarka, 5 stron: tylko odpowiedzi 404 na wewnętrzne adresy Streamlita `/_stcore/`. Żadnych żądań poza aplikację.
- Tom wybrany w jednej sesji nie pojawia się w drugiej.

### Zakazy

| Sprawdzenie | Wynik |
|---|---|
| `set_option`, `components.v1` | brak |
| Adresy zewnętrzne ładowane przez aplikację | brak; linki pod zdjęciami tylko otwierają nową kartę |
| `requirements*.txt`, `.streamlit/` | bez zmian |
| Odwołania do `DOCS/` w kodzie | brak |
| `data-testid` poza `km/theme.py` | brak; style stron używają własnych prefiksów |
| Hasła, klucze, adresy e-mail | brak; commity mają adres noreply |
| Dane wpisane w kod zamiast w `data/` | brak |

### Kod

- **Stan (§7):** widżety mają własne klucze, a klucze wspólne przetrwają zmianę strony. Brak stanu wspólnego dla sesji i zmian obiektów z `st.cache_data`.
- **Zabezpieczenie tekstu:** wpisałem znacznik HTML do pól tekstowych tomów, postaci, zaklęć, eliksirów, miejsc i pytań. Na żadnej stronie nie trafił do HTML bez zabezpieczenia.
- **Błędny plik danych:** na każdej z 5 stron daje `st.error` z nazwą pliku i rekordem.

### Kryteria odbioru

Każde kryterium stron 02–06, które da się sprawdzić testem, ma test z istotną asercją. Nie ma `skip` ani `xfail`. Zgodność z makietą (04, 05), wygląd sieci (03) i odcienie szarości (03) wymagają oceny na zrzutach, więc ich nie oceniałem.

| Spec | Główne testy |
|---|---|
| 02 | `test_spine_widths_and_heights`, `test_shelf_with_keyboard_only`, `test_volume_survives_other_page`, `test_liquid_colors_do_not_follow_the_theme`, `test_drawers_open_their_pages`, `test_envelope_opens_the_quiz`, `test_search_opens_hermione`, `test_map_labels_in_browser`, `test_page_fits_without_vertical_scrolling` |
| 03 | `test_walk_through_the_network`, `test_every_person_opens`, `test_layout_is_deterministic_and_starts_at_the_top`, `test_real_people_have_clean_geometry`, `test_300_people_render_fast_with_constant_widgets`, `test_page_fits_without_vertical_scrolling` |
| 04 | `_state()` i `_wait_spell()` w testach filtrów i przewracania, `test_everything_fits_without_vertical_scrolling`, `test_spell_with_only_zeros`, `test_caster_opens_the_character_card` |
| 05 | `test_feet_lead_from_stop_to_stop`, `test_every_photo_is_small_and_has_a_free_licence`, `test_nothing_is_loaded_from_the_internet`, `test_everything_fits_with_every_place`, `test_film_filter*`, `test_labels_do_not_collide` |
| 06 | `test_every_house_is_reachable`, `test_tie_*`, `test_random_answers_keep_all_rules`, `test_leaving_the_page_keeps_answers`, `test_theme_changes_only_on_the_result`, `test_whole_quiz_with_keyboard_only`, `test_characters_button_sets_the_filter` |

## Zmienione pliki

Moje: ten raport i pliki pomocnicze w `raporty/zrzuty/km-reviewer-strony-r0/` (poza gitem). Kopię projektu do jednej próby miałem w katalogu tymczasowym sesji i ją usunąłem.

Sprawdzone zmiany (70 plików), przypisane do specyfikacji:

- **02–06:** strony, komponenty, dane i testy z list **Pliki**. `km/components/drawers.py` i `static/places/*.jpg` nie są w raportach budowniczych, bo powstały później. Są w specyfikacjach 02 i 05.
- **Fundament:** każda zmiana ma uzasadnienie w obecnej specyfikacji.
  - `app.py`, `km/ui.py`, `km/theme.py`, `tools/screenshot.py`, `tests/test_app.py`: nowa nazwa, brak stopki i klucza `route`
  - `km/data.py`, `tests/test_data.py`: nowe pola i typy relacji z `dane.md`
  - `static/icons/heart.svg`, `home.svg`: `zasady.md` §5
- **`.gitattributes`:** wpis `*.jpg binary`, potrzebny do zdjęć.
- **`CLAUDE.md`, `.claude/`, `spec/`:** nazwa aplikacji i ustalenia właściciela.
- **`data/places.json`:** `in_film`, `on_site` i `films` zgadzają się z propozycjami kuratora poza końcówką `in_film` dla Glenfinnan („znów tędy przejeżdża” zamiast „przejeżdża tędy ostatni raz”). Kurator oznaczył ten fragment jako niepewny.

## Odstępstwa od specyfikacji

Nowe, spoza raportów budowniczych: uwaga 2 (rozmiar pisma).

Wyjątek z `zasady.md` §4 dla tytułu Mapy jest poprawny: najniższy kontrast to 3,57:1 (Slytherin na `#E3D3AC`). Policzyłem go osobno, `tests/test_theme.py` go nie sprawdza.

## Prośby o zmiany w cudzych plikach

Uwagi 1–6 poniżej, każda z właścicielem pliku.

## Rekordy „do weryfikacji”

| Zbiór | Do weryfikacji |
|---|---|
| `relations` | 302 z 302 |
| `spells` | 25 z 25 (celowo) |
| `potions` | 6 z 6 (celowo) |
| `volumes` | 7 z 7 |
| `characters`, `places`, `houses`, `quiz` | 0 |

## Otwarte problemy

### Uwagi

1. **ważna: testy Strony głównej i Mapy zależą od liczby i doboru rekordów.**
   - Według `dane.md` zbiory mogą rosnąć bez zmian w kodzie. Na kopii projektu dodałem 2 postacie, zaklęcie „Lumos Maxima” i jedno miejsce poza trasą. Nie przeszło 13 testów (9 w `test_home.py`, 4 w `test_map.py`), choć ich asercje wskazują na założenia testów, a nie na błąd aplikacji. Testy Postaci, Zaklęć, Tiary i danych przeszły.
   - `tests/test_home.py:385` i `:439`: wpisane na stałe „postaci”, a przy 102–104 osobach poprawna forma to „postacie”.
   - `tests/test_home.py:222`, `:224`, `:236`, `:485`: zakładają, że zapytanie ma dokładnie jeden wynik. Wiersz 222 („smierc”) nie zawiódł w próbie, ale ma to samo założenie.
   - `tests/test_home.py:119` i `tests/test_map.py:130`: zakładają, że każde miejsce jest na trasie.
   - `tests/test_map.py:410`: wpisana liczba 12 przygaszonych miejsc.
   - Oczekiwana zmiana: oczekiwane wartości liczyć z danych (`plural_pl`, `ROUTE`, `len(PLACES)`) albo używać danych testowych z `data_dir`.
   - Właściciel: 02 (`test_home.py`) i 05 (`test_map.py`).

2. **drobna: `views/characters.py:31`, napis „Tom” ma 12 px.**
   - Widać go przy aktywnym filtrze tomu (pomiar w przeglądarce). `zasady.md` §5 dopuszcza najmniej 12,5 px, a ta sama książka na Zaklęciach ma już 12,5 px.
   - Oczekiwana zmiana: `12.5px`. Właściciel: 03.

3. **drobna: `views/quiz.py:278`, opis wyniku bywa nieprawdziwy.**
   - Po wyniku Slytherin i zmianie motywu w nagłówku na Hufflepuff strona nadal pisze „Strona przyjęła barwy twojego domu” (potwierdzone w `AppTest`). Tego zdania nie ma w specyfikacji, a `page_header()` nie wymaga już opisu.
   - Oczekiwana zmiana: usunąć opis albo pokazywać go tylko wtedy, gdy motyw jest domem z wyniku. Właściciel: 06.

4. **drobna: `views/map.py:144` i `views/spells.py:120`, pusty zbiór kończy stronę wyjątkiem.**
   - Plik z `"items": []` przechodzi walidację, a strona pokazuje `IndexError: list index out of range` zamiast czytelnego komunikatu. Prawdziwych danych to nie dotyczy.
   - Oczekiwana zmiana: `km/data.py` zgłasza `DataError` przy pustym `places` i `spells`. Właściciel: 01.

5. **drobna: `km/ui.py:169`, `active_filter()` nie jest używana przez żadną stronę.**
   - Strony mają zamiast niej otwartą książkę, a `spec/01-fundament.md` nadal wymienia plakietkę dla trzech stron. Funkcję wywołuje tylko `tests/test_ui.py`.
   - Oczekiwana zmiana: usunąć funkcję, jej style i test oraz poprawić specyfikację, najlepiej razem z wydzieleniem `volume_book`. Właściciel: 01, specyfikacja: orkiestrator.

6. **drobna: nieaktualne opisy.**
   - `km/data.py:5` wspomina o liście ikon, której walidacja już nie czyta. Właściciel: 01.
   - `spec/dane.md:123` mówi o dziesięciu miejscach (jest 9), a `:167` o 25 postaciach (minimum to 100). Właściciel: orkiestrator.
   - Oczekiwana zmiana: poprawić te trzy zdania.

### Znane sprawy odłożone na integrację (potwierdzone)

- `route_km` i `haversine_km` w `km/geo.py` wywołuje tylko `tests/test_geo.py`.
- `volume_book`, `BOOK_SVG` i ich style są powtórzone w `views/characters.py` i `views/spells.py`. Kopie już się różnią (uwaga 2), więc warto wydzielić je do `km/ui.py`.
- Wyjątek dla pól roboczych (`_DRAFT_FIELDS` w `km/data.py`) można usunąć bez zmian w danych: testy stron potwierdzają, że wszystkie te pola są wypełnione.
- `km/components/spellbook.py:162-163` nadpisuje style `volume_squares` przez `!important` i dopasowanie do tekstu `aria-label`. Budowniczy 04 prosił o wariant na jasne tło.

### Podejrzenia

brak

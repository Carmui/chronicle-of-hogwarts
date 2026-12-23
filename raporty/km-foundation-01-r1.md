# km-foundation, zadanie 01, runda r1

## Status

`gotowe z uwagami`: poprawione są wszystkie uwagi recenzenta (1–5), problemy QA (1–6) i rozjazd adresu z motywem po „Wstecz”. Kod jest dopasowany do `spec/` zmienionego w trakcie tej rundy. Zostają odstępstwa opisane niżej.

- **Testy:** `pytest tests/test_theme.py tests/test_data.py tests/test_geo.py tests/test_ui.py tests/test_app.py` → **200 passed** (w r0 było 164).
- **Skuteczność testów:** na kopii projektu cofnąłem po kolei każdą poprawkę zachowania lub wyglądu (12 prób, przed dopasowaniem do zmian w `spec/`). W każdej próbie nie przeszedł co najmniej jeden test. Uwagi 4 (zmiana nazwy funkcji) tak nie sprawdzałem; testy importują nową nazwę, więc bez niej się nie uruchomią.
- **Zrzuty:** `raporty/zrzuty/km-foundation-01-r1/`, 40 plików (5 stron × 4 motywy × 1280 i 1600 px), wszystkie ze `scrollWidth` równym szerokości okna. Obejrzane na arkuszach `sheet-<strona>.png` (skala około 50%). Stany i wąskie okna: `state-*.png` i `sheet-states.png`. Po zmianie koloru fokusu odnośnika „Przejdź do treści” powtórzony jest tylko `state-skip-focus.png`; `sheet-states.png` pokazuje jeszcze poprzedni kolor.
- **Konsola serwera na porcie 8510:** bez błędów i ostrzeżeń. Proces zamknięty.

### Uwagi recenzenta

| Nr | Poprawka | Test |
|---|---|---|
| 1 | W rekordzie „do weryfikacji” brak to `[]` w `characters.volumes` i `spells.uses_by_volume`, a `null` w pozostałych polach z listy. Sam wyjątek zostaje. | `test_missing_value_is_an_empty_list_only_in_list_fields` (11 pól, oba przypadki) |
| 2 | `sample_note(meta, detail)` przyjmuje dalszy ciąg tekstu. Nowa `sample_text(meta, detail)` zwraca sam tekst do komponentu. Styl `.km-sample` jest w `COMPONENT_CSS`. | `test_sample_text`, `test_shared_elements_in_the_browser` |
| 3 | `filter_pills(..., align="right")` | `test_shared_elements_in_the_browser` |
| 4 | `_icon_mask` to teraz publiczne `km.theme.icon_mask(name)` z przykładem w docstringu. | `test_shared_elements_in_the_browser`, `test_icon_urls_are_local` |
| 5 | Stopka i `sync_aria()` rysują się także po `st.stop()`. | `test_footer_is_drawn_after_st_stop` |

Uwaga 5: blok `finally` nie pomaga, bo po `st.stop()` Streamlit odrzuca każdy następny element. Dlatego `app.py` rezerwuje miejsce na treść, rysuje stopkę i `sync_aria()`, a dopiero potem uruchamia stronę. Kolejność na ekranie się nie zmienia.

### Problemy QA

| Nr | Poprawka | Test |
|---|---|---|
| 1 | Obrys fokusu w menu (2 px, odstęp 2 px, `on_dark`) jest wokół tekstu linku i widać go w całości. | `test_menu_focus_outline_is_fully_visible` (390, 1000, 1280, 1600 px) |
| 2 | Nazwy w menu łamią się tylko między wyrazami. | `test_narrow_header_fits_and_keeps_words_whole` (900–1160 px) |
| 3 | Ciaśniejszy układ nagłówka zaczyna się poniżej 1160 px, a nie 1120 px, więc przełącznik mieści się w oknie. | jw. |
| 4 | Po Enter i spacji fokus zostaje na wybranym domu lub pigułce, z widocznym obrysem. | `test_house_switch_is_accessible`, `test_shared_elements_in_the_browser`, `test_mouse_click_elsewhere_does_not_bring_focus_back` |
| 5 | „Przejdź do treści” przenosi fokus do treści strony, a obrys to pokazuje. Następny Tab nie wraca do nagłówka. | `test_skip_link_moves_focus_past_the_header` |
| 6 | Poniżej 900 px nagłówek ma dwa rzędy. Menu, które się nie mieści, przewija się w swoim rzędzie, a bieżąca strona i link z fokusem są przewijane do widoku. | `test_header_has_two_rows_below_900` (360–899 px) |

### „Wstecz” i `?dom=`

Podejrzenie recenzenta się potwierdziło: po „Wstecz” motyw zostawał, adres miał stary dom, a odświeżenie zmieniało motyw. Teraz adres dostaje bieżący motyw sesji, bez dodatkowego wpisu w historii. „Wstecz” nadal nie cofa samej zmiany motywu. Test: `test_address_follows_the_house_after_going_back`.

Skutek uboczny: wejście bez `?dom=` albo z błędną wartością od razu poprawia adres, np. na `?dom=gryffindor`.

### Dopasowanie do zmian w `spec/` (14:33)

- **`relations.id`** (`dane.md`): musi być równe `<source_id>--<target_id>`, inaczej `DataError` z plikiem i id rekordu. Wszystkie 10 relacji to spełnia. Testy: `test_relation_id_is_built_from_both_characters` (także poprawne slugi niezgodne z polami), `test_character_has_no_relation_with_itself`.
- **Puste pola** (`dane.md`): lista w `_DRAFT_FIELDS` i zapis braku zgadzają się ze specyfikacją. Komentarz w kodzie mówi, że wyjątek znika w kroku 7.
- **Fokus na ciemnym tle** (`zasady.md` §10): nagłówek był zgodny. Odnośnik „Przejdź do treści” leży na nagłówku, a miał obrys w kolorze `t`; teraz ma `on_dark`. Test: `test_skip_link_is_in_polish`.
- **Przewijanie** (`zasady.md` §6) i **kreska w menu** (`01`): kod był już zgodny.

### Kryteria odbioru

- [x] Pięć stron otwiera się z menu i z bezpośredniego adresu.
- [x] Kliknięcie domu przemalowuje nagłówek i treść bez przeładowania; wybór zostaje na innych stronach.
- [x] Dwa konteksty przeglądarki mają jednocześnie różne motywy.
- [x] `?dom=ravenclaw` działa, `?dom=xyz` daje Gryffindor bez komunikatu.
- [x] Nagłówek ma 76 px i jeden rząd przy 1280 px.
- [x] Uszkodzony JSON daje komunikat z nazwą pliku i id rekordu (przy błędzie składni: z numerem wiersza).
- [x] `load_*` czyta z `KM_DATA_DIR`, a `data/` zostaje nietknięty.
- [x] Testy kontrastu przechodzą.
- [x] `project()`: deterministyczne, 10 miejsc w polu, położenie Glenfinnan.
- [x] `route_km` dla trasy domyślnej.
- [x] `AppTest` uruchamia 5 stron bez wyjątków.
- [x] `sort_key_pl`, `normalize`, `plural_pl`.
- [x] `pick_list` z 300 wierszami: mysz, klawiatura, widoczność wyboru.

## Zmienione pliki

- `app.py`
- `km/theme.py`, `km/ui.py`, `km/data.py`
- `tests/test_app.py`, `tests/test_ui.py`, `tests/test_data.py`, `tests/test_theme.py`
- `tools/screenshot.py` (tylko docstring `open_page`: stopka nie oznacza już końca rysowania, decyduje o nim `wait_ready`)

Pliki `data/` i `views/` są bez zmian.

## Odstępstwa od specyfikacji

Z rundy r0 zostają:

1. Między 900 a 1159 px (w r0 do 1119 px) nagłówek ma mniejsze odstępy i marginesy 20 px, a nazwy w menu mogą zająć dwa wiersze.
2. `views/home.py` poza `page_header` wczytuje dane, bo opis strony składa się z policzonych liczb.
3. Dodatki spoza specyfikacji: `sync_aria()`, polski odnośnik „Przejdź do treści”, ikona karty przeglądarki, `primaryColor` i `gatherUsageStats = false` w `config.toml`.

Nowe:

4. `sync_aria()` poza atrybutami ARIA oddaje fokus po zmianie wyboru, obsługuje odnośnik do treści, przewija wąskie menu i poprawia `?dom=` w adresie. Streamlit nie ma na to własnych opcji.
5. Na przyciskach domów obrys fokusu nadal ma odstęp 5 px zamiast 2 px, żeby nie zlewał się z obwódką aktywnego domu. QA przekazał to do decyzji właściciela.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

Bez zmian względem r0: `volumes` 7, `characters` 11, `relations` 10, `spells` 8, `potions` 6, `places` 10. Do etapu 03 `house: null` u większości postaci znaczy „dom niewpisany”, a nie „spoza czterech domów”.

## Otwarte problemy

1. Przy 360–390 px przełącznik motywu zostawia na menu około 125–155 px, więc widać naraz jeden lub dwa linki. Pasek przewijania jest ukryty, więc o dalszych linkach świadczy tylko ucięty tekst, a przy 360 px czasem nic.
2. Przy starcie Streamlit sprawdza zewnętrzny adres IP, żeby wypisać „External URL” w konsoli. Robi to serwer, nie strona.
3. Wbudowane komunikaty Streamlita, np. o utracie połączenia, są po angielsku.
4. Na podstronach konsola przeglądarki pokazuje odpowiedzi 404 dla `/<strona>/_stcore/...`. To normalne zachowanie Streamlita.

# km-foundation, zadanie 01, runda r0

## Status

`gotowe z uwagami`: wszystkie kryteria odbioru są spełnione, ale są odstępstwa i prośby o doprecyzowanie `spec/`.

- Testy: `pytest tests/test_theme.py tests/test_data.py tests/test_geo.py tests/test_ui.py tests/test_app.py` → **164 passed**.
- Zrzuty: 40 plików (5 stron × 4 motywy × 1280 i 1600 px) w `raporty/zrzuty/km-foundation-01-r0/`. Szerokość treści nigdzie nie przekracza okna. Obejrzane były górne pasy (210 px) wszystkich 40 zrzutów i jeden zrzut w całości. Resztę każdego obrazu sprawdziło porównanie pikseli: poniżej jest tylko stopka, zawsze w tym samym miejscu.
- Po zrobieniu zrzutów zmieniła się jedna reguła CSS: ukrycie angielskiego tekstu odnośnika „Skip to main content”, widocznego tylko po naciśnięciu Tab. Sprawdza ją test, zrzutów nie powtarzano.
- Konsola serwera na porcie 8510: bez błędów i ostrzeżeń. Proces zamknięty.

### Kryteria odbioru

- [x] Pięć stron otwiera się z menu i z bezpośredniego adresu (`test_direct_address`, `test_menu_opens_every_page_and_keeps_house`).
- [x] Kliknięcie domu przemalowuje nagłówek i treść bez przeładowania; wybór zostaje na innych stronach.
- [x] Dwa konteksty przeglądarki mają jednocześnie różne motywy.
- [x] `?dom=ravenclaw` działa, `?dom=xyz` daje Gryffindor bez komunikatu.
- [x] Nagłówek ma 76 px i jeden rząd przy 1280 px (także przy 1439, 1440 i 1600).
- [x] Uszkodzony JSON daje komunikat z nazwą pliku i id rekordu. Przy błędzie składni id nie istnieje, więc komunikat podaje numer wiersza.
- [x] `load_*` czyta z `KM_DATA_DIR`, a `data/` zostaje nietknięty.
- [x] Testy kontrastu przechodzą.
- [x] `project()` jest deterministyczne, 10 miejsc mieści się w polu, położenie Glenfinnan się zgadza.
- [x] `route_km` daje `[82, 70, 51, 245, 101, 69, 72, 282]` i 972.
- [x] `AppTest` uruchamia 5 stron bez wyjątków.
- [x] `sort_key_pl`, `normalize`, `plural_pl` (także 12–14 i 22–24).
- [x] `pick_list` z 300 wierszami: mysz, klawiatura i widoczność wybranego wiersza.

## Zmienione pliki

Wszystkie są nowe:

- `app.py`, `.streamlit/config.toml`
- `km/__init__.py`, `km/theme.py`, `km/data.py`, `km/ui.py`, `km/geo.py`, `km/components/__init__.py`, `km/components/pick_list.py`
- `views/{home,characters,spells,map,quiz}.py`
- `data/{volumes,houses,characters,relations,spells,potions,places,quiz}.json`, `data/geo/uk_ie.json`
- `static/icons/*.svg` (13 ikon)
- `tests/conftest.py`, `tests/test_{theme,data,geo,app,ui}.py`
- `tools/screenshot.py`, `tools/build_geo.py`

## Odstępstwa od specyfikacji

1. **Puste pola w zalążkach.** `01` każe wpisać `null` tam, gdzie wartości nie znamy, a `dane.md` wymaga w tych polach tekstu lub liczby. Walidator dopuszcza `null` albo pustą listę tylko w rekordach z `source` równym `"do weryfikacji"` i tylko w polach: `characters.volumes`; `relations.strength`, `note`; `spells.category`, `description`, `wand_path`, `uses_by_volume`; `potions.effect`, `appearance`, `color`; `places.fact`. Rekord ze źródłem musi mieć je wypełnione. **Strony 02–06 muszą te pola uzupełnić albo obsłużyć brak wartości.**
2. **`relations.id`.** Przykład z `dane.md` (`hermione-granger--draco-malfoy`) nie pasuje do podanego tam wyrażenia dla sluga. Dla relacji dozwolone są dwa slugi połączone `--`.
3. **Pomiar poziomego przewijania.** Streamlit przewija treść we własnym elemencie, więc `document.documentElement.scrollWidth` z `zasady.md` §6 zawsze równa się szerokości okna i niczego nie wykrywa. `tools/screenshot.py` ma funkcję `scroll_width(page)`, która mierzy też ten element. Zrzuty obejmują całą przewijaną treść.
4. **Fokus w nagłówku** ma kolor `on_dark`, a nie `t`, bo `t` na `dd` jest prawie niewidoczne.
5. **Margines 22 px kreski w menu** jest niejednoznaczny. Kreska ma pełną szerokość linku i leży na dolnej krawędzi paska, a link ma wysokość 76 px.
6. **Między 900 a 1119 px** nagłówek ma mniejsze odstępy (marginesy 20 px), a nazwy w menu mogą zająć dwa wiersze. Inaczej nie zmieściłby się w jednym rzędzie.
7. **`views/home.py`** poza `page_header` wczytuje dane, bo opis strony składa się z policzonych liczb.
8. **Dodatki, których specyfikacja nie wymienia:**
   - `sync_aria()` w `km/ui.py`: `st.button` i `st.page_link` nie przyjmują `aria-label`, `aria-pressed` ani `aria-current`, więc dopisuje je mały komponent v2;
   - polska nazwa odnośnika „Przejdź do treści” zamiast angielskiej ze Streamlita;
   - ikona karty przeglądarki `moon`;
   - w `config.toml`: `primaryColor` (`ink2`, zamiast domyślnej czerwieni) i `gatherUsageStats = false`, żeby aplikacja nie wysyłała statystyk do internetu.
9. **`?dom=`** jest czytane tylko na początku sesji. Przycisk „Wstecz” w przeglądarce zmienia stronę, ale nie cofa motywu.

## Prośby o zmiany w cudzych plikach

Dotyczą `spec/` (właściciel projektu lub orkiestrator):

1. `spec/dane.md`: opisać wyjątek dla pustych pól w rekordach „do weryfikacji” (odstępstwo 1) i format `relations.id` (odstępstwo 2).
2. `spec/zasady.md` §6: zastąpić `document.documentElement.scrollWidth <= innerWidth` pomiarem `scroll_width(page)` z `tools/screenshot.py`. Bez tego agenci stron i `km-visual-qa` mogą przeoczyć poziome przewijanie.
3. `spec/zasady.md` §10: dopuścić `on_dark` jako kolor fokusu na ciemnym tle. Ten sam problem wróci na panelu mapy i ciemnych kartach.

## Rekordy „do weryfikacji”

- `volumes`: 7, `characters`: 11, `relations`: 10, `spells`: 8, `potions`: 6, `places`: 10 (czyli wszystkie w tych zbiorach).
- `characters`: poza Hermioną `house` to `null`, bo specyfikacja nie podaje domów. **`null` oznacza w schemacie „spoza czterech domów”, więc do czasu uzupełnienia przez 03 jest to informacja nieprawdziwa** dla większości tych osób. Pełne nazwiska spoza specyfikacji (np. Weasley, Lovegood) też wymagają sprawdzenia.
- `volumes`: tytuły poza „Czarą Ognia” nie pochodzą ze specyfikacji.
- `places`: `label_side` i `label_dy` to wartości startowe (`right`, `0`), do ustawienia w 05.
- `houses` i `quiz` mają `"opracowanie własne"`. W `quiz` 6 pytań ma tekst zastępczy.

## Otwarte problemy

1. Przy starcie Streamlit sprawdza zewnętrzny adres IP, żeby wypisać „External URL” w konsoli. Robi to serwer, nie strona. Można to wyłączyć przez `browser.serverAddress`, ale wtedy trzeba znać adres wdrożenia.
2. Wbudowane komunikaty Streamlita, np. o utracie połączenia z serwerem, pozostają po angielsku.
3. Na podstronach konsola przeglądarki pokazuje odpowiedzi 404 dla `/<strona>/_stcore/...`. Tak Streamlit szuka adresu serwera; aplikacja działa poprawnie, a test pomija tylko te wpisy.

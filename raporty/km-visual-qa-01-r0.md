# km-visual-qa, zadanie 01, runda r0

## Status

`gotowe z uwagami`: wszystkie kryteria odbioru z `spec/01` są spełnione, jest 6 problemów do poprawy (1 ważny, 5 drobnych). Blokujących brak.

Zakres sprawdzenia:

- 40 świeżych zrzutów (5 stron × 4 motywy × 1280 i 1600 px) w `raporty/zrzuty/km-visual-qa-01-r0/`, wszystkie z `scrollWidth` równym szerokości okna. Obejrzane na 5 arkuszach `sheet-<strona>.png` (skala około 50%), stany i błędy w pełnej skali.
- Pomiary i interakcje w Chromium (Playwright): szerokości od 360 do 1920 px, menu, logo, adresy bezpośrednie, Wstecz/Dalej, odświeżenie, `?dom=`, dwa konteksty, mysz i klawiatura, ograniczony ruch, uszkodzony JSON.
- `pick_list` (300 wierszy), `filter_pills`, `active_filter`, `empty_state` i `volume_squares` sprawdzone w małej aplikacji testowej `ui_app.py` z folderu zrzutów, bo puste strony ich nie rysują.
- `pytest` (theme, data, geo, ui, app): 164 passed.
- Konsola serwera aplikacji: bez błędów i ostrzeżeń. Konsola przeglądarki: tylko błędy 404 dla `/<podstrona>/_stcore/health` i `host-config` (znane zachowanie Streamlita, strona działa). Aplikacja testowa zgłosiła brak folderu `static` i 404 fontu, co wynika z jej położenia, nie z projektu.
- Żadnych żądań poza `localhost`.
- Procesy uruchomione przeze mnie na porcie 8521 zamknięte.

### Kryteria odbioru

| Kryterium | Wynik | Jak sprawdzone |
|---|---|---|
| Pięć stron z menu i z adresu | spełnione | przeglądarka, tytuły kart „<Strona> · Chronicle of Hogwarts” |
| Kliknięcie domu przemalowuje bez przeładowania, wybór zostaje | spełnione | znacznik w `window` przetrwał klik i 5 przejść |
| Dwie karty z różnymi motywami | spełnione | dwa konteksty, także dwie karty w jednym |
| `?dom=ravenclaw` i `?dom=xyz` | spełnione | także pusty i `RAVENCLAW` dają Gryffindor bez komunikatu |
| Nagłówek 76 px, jeden rząd przy 1280 px | spełnione | zmierzone 76 px, brak nachodzenia i wyjścia poza okno |
| Uszkodzony JSON: plik i id | spełnione | `data/places.json, rekord "londyn": pole „lat” musi być liczbą` (`state-broken-home.png`) |
| `load_*` czyta z `KM_DATA_DIR` | spełnione | testy; aplikacja też czytała z podmienionej kopii |
| Testy kontrastu | spełnione | `test_theme.py` |
| `project()` | spełnione | `test_geo.py` |
| `route_km` | spełnione | `test_geo.py` |
| `AppTest` 5 stron | spełnione | `test_app.py` |
| `sort_key_pl`, `normalize`, `plural_pl` | spełnione | `test_ui.py` |
| `pick_list` z 300 wierszami | spełnione | mysz, strzałki, Home, End, Enter, spacja; wybrany wiersz zawsze widoczny, jeden przystanek Tab |

### Zmierzone i zgodne ze specyfikacją

Tło nagłówka `dd`, bez cienia, marginesy 40 px; logo: ikona 26 px w `a`, napis Gelasio 700 24 px (20 px poniżej 1440); menu 15 px/500, 80% i 100%, odstęp 34 px (22 px poniżej 1440), kreska 3 px w `a`; przyciski 38 px, ikona 20 px, odstęp 8 px, obwódka aktywnego 2 px w `a` z odstępem 2 px, `aria-label` i `aria-pressed`; kolory 4 motywów; H1 44 px; opis 16 px; stopka 12,5 px `ink2`; najmniejszy tekst 12,5 px; przy `reduce` zero animacji i przejść.

## Zmienione pliki

- `raporty/km-visual-qa-01-r0.md`
- `raporty/zrzuty/km-visual-qa-01-r0/` (zrzuty, skrypty, logi, kopia danych z uszkodzonym rekordem)

Poza projektem pytest zostawił folder tymczasowy `%TEMP%\km-visual-qa-pytest`.

## Odstępstwa od specyfikacji

Potwierdzone, do decyzji właściciela (nie liczę ich jako błędów do poprawy):

1. Fokus w nagłówku ma kolor `on_dark`, a `zasady.md` §10 mówi `t` (odstępstwo 4 budowniczego).
2. Na przyciskach domów obrys fokusu ma odstęp 5 px zamiast 2 px, żeby nie zlewał się z obwódką aktywnego domu.
3. „Kreska 3 px ... z wewnętrznym marginesem 22 px” (`01`, Nagłówek) jest niejednoznaczne. Kreska ma dokładnie szerokość tekstu linku (`left: 0`, `right: 0`), bez 22 px marginesu (odstępstwo 5 budowniczego).

## Prośby o zmiany w cudzych plikach

Brak poza poprawkami z „Otwartych problemów” (pliki etapu 01).

## Rekordy „do weryfikacji”

Brak (nie sprawdzałem treści danych).

## Otwarte problemy

### 1. Obrys fokusu linków menu jest ucięty (ważny)

- Miejsce: każda strona, każdy motyw, 1280 i 1600 px.
- Spec: `zasady.md` §10, „widoczny fokus: obrys 2 px ... z odstępem 2 px”.
- Jest: link ma `top: 0` i wysokość 76 px, czyli całą wysokość paska. Górna krawędź obrysu wypada poza okno, a dolna na jasnym tle pod paskiem, gdzie `on_dark` jest niewidoczny. Widać tylko dwie pionowe kreski.
- Kroki: otworzyć `/mapa?dom=slytherin`, nacisnąć Tab do „Postacie”.
- Zrzuty: `bug-menu-focus.png`, `focus-4.png`.
- Plik: `km/theme.py` (`_header_css`, `SEL_MENU`).

### 2. Słowo „Postacie” łamie się na „Posta / cie” (drobny)

- Miejsce: każda strona, okno od 900 do około 1060 px (1069 px jeszcze dobrze, 1059 px już źle).
- Spec: `01`, Nagłówek (5 linków w jednym rzędzie z przełącznikiem od 900 px). Specyfikacja nie mówi wprost o łamaniu słów, ale nazwa strony w menu jest nieczytelna.
- Jest: wszystkie linki mają 2 wiersze, „Postacie” jest rozcięte w środku wyrazu.
- Kroki: otworzyć `/` przy szerokości 900 lub 960 px.
- Zrzuty: `bug-wrap-900.png`, `bug-wrap-960.png`.
- Plik: `km/theme.py` (media query `max-width: 1119.98px`).

### 3. Przełącznik motywu wychodzi poza okno przy 1120–1132 px (drobny)

- Miejsce: każda strona, okno 1120–1132 px.
- Spec: `01`, Nagłówek, „pasek na całą szerokość okna ... elementy w jednym rzędzie”. Wymóg braku przewijania z `zasady.md` §6 zaczyna się od 1280 px.
- Jest: prawa krawędź przycisku Hufflepuffu to 1133 px, `scroll_width` = 1133 przy oknie 1120 px (przycisk ucięty, poziome przewijanie).
- Kroki: otworzyć `/` przy szerokości 1120 px.
- Zrzut: `bug-overflow-1120.png`.
- Plik: `km/theme.py` (próg 1119,98 px).

### 4. Po wybraniu domu lub pigułki klawiaturą fokus znika (drobny)

- Miejsce: nagłówek na każdej stronie; `filter_pills` (użyją go 03, 04, 05).
- Spec: `zasady.md` §10, obsługa klawiatury i widoczny fokus.
- Jest: po Enter lub spacji na nieaktywnym przycisku `document.activeElement` to `body`, obrysu nie ma. Następny Tab wraca na ten sam przycisk, więc pozycja nie ginie. Na już aktywnym przycisku fokus zostaje. Prawdopodobna przyczyna: zmiana typu `secondary` na `primary` tworzy przycisk od nowa.
- Kroki: otworzyć `/`, Tab do „Motyw: Slytherin”, Enter.
- Zrzuty: `bug-focus-Enter.png`, `bug-focus-Space.png`.
- Plik: `app.py`, `km/ui.py`.

### 5. „Przejdź do treści” nie omija nagłówka (drobny)

- Miejsce: każda strona.
- Spec: `zasady.md` §14 p. 3 („każda kontrolka coś zmienia, a zmiana jest widoczna”) i §10 (widoczny fokus). Sam odnośnik nie jest w specyfikacji, budowniczy nadał mu polską nazwę (jego odstępstwo 8).
- Jest: odnośnik prowadzi do `stMain`, który zawiera także nagłówek. Po Enter fokus jest na `stMain` bez widocznego obrysu, a następny Tab trafia na logo, czyli na pierwszy element nagłówka.
- Kroki: otworzyć `/postacie`, Tab, Enter, Tab.
- Zrzuty: `bug-skip-1.png`, `bug-skip-2.png`.
- Plik: `km/theme.py` (`SEL_SKIP`), `km/ui.py`.

### 6. Na wąskim oknie menu zajmuje więcej niż drugi rząd (drobny)

- Miejsce: każda strona, okno poniżej około 780 px.
- Spec: `01`, Nagłówek, „Poniżej 900 px menu i przełącznik motywu przechodzą do drugiego rzędu”.
- Jest: od 779 px nagłówek ma 156 px, a przy 390 i 360 px ma 288 px, z linkami menu jeden pod drugim obok przełącznika.
- Kroki: otworzyć `/` przy szerokości 390 px.
- Zrzuty: `bug-phone-390.png`, `w390.png`.
- Plik: `km/theme.py` (media query `max-width: 899.98px`).

### Niesprawdzone

- Działanie z czytnikiem ekranu (sprawdzone tylko atrybuty ARIA).
- Przeglądarki inne niż Chromium.

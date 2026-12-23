# km-visual-qa, zadanie 01, runda r1

## Status

`gotowe z uwagami`: problemy 1–6 z r0 są naprawione, nowych błędów do poprawy nie znalazłem, wszystkie kryteria odbioru z `spec/01` są spełnione. Uwaga dotyczy jednego odstępstwa od specyfikacji, które czeka na decyzję właściciela (niżej).

### Problemy z r0

| Nr | Problem | Wynik | Sprawdzenie |
|---|---|---|---|
| 1 | Ucięty obrys fokusu w menu | naprawione | obrys 2 px `on_dark` wokół tekstu, cały widoczny przy 1280 i 390 px (`tab1280-6.png`, `tab390-7.png`) |
| 2 | „Posta / cie” | naprawione | przy 900–1059 px nazwy łamią się tylko między wyrazami, „Postacie” w jednym wierszu (`w900.png`) |
| 3 | Przełącznik poza oknem przy 1120–1132 px | naprawione | prawa krawędź ostatniego przycisku 1100 px przy oknie 1120 i 1112 px przy 1132, `scroll_width` równy szerokości |
| 4 | Fokus znika po wyborze domu lub pigułki | naprawione | Enter i spacja przy 390, 1280 i 1600 px; 24 przełączenia z rzędu bez utraty fokusu; pigułka po Enter trzyma fokus; kliknięcie myszą nie zostawia obrysu |
| 5 | „Przejdź do treści” nie omija nagłówka | naprawione | Enter przenosi fokus na treść z widocznym obrysem w `t`, następny Tab nie wraca do nagłówka (`skip1280-0-b.png`) |
| 6 | Poniżej 900 px więcej niż dwa rzędy | naprawione | nagłówek 112 px (dwa rzędy) przy 360–899 px; aktywny link jest przewinięty do widoku |

### Błędy wprowadzone przez poprawki

Nie znalazłem.

- Progi: 899 px daje 112 px i dwa rzędy, 900 px daje 76 px i jeden rząd. Przy 1159 px marginesy 20 px, przy 1160 px 40 px i odstęp menu 22 px. Na żadnej z 18 szerokości od 360 do 1920 px nie ma poziomego przewijania ani nachodzenia.
- „Wstecz”, „Dalej” i odświeżenie: motyw zostaje ten sam, adres ma zgodne `?dom=`. Wejście bez `?dom=` i z błędną wartością poprawia adres na `?dom=gryffindor`, bez komunikatu.
- Kolejność rysowania (próbkowanie co klatkę przy 1280 i 390 px): stopka pojawia się razem ze stylem i tytułem i ani razu nie zmienia położenia (761 px i 743 px). Zmiana domu nie rusza układu. Przy zmianie strony tytuł znika na około 65 ms, nagłówek i stopka stoją w miejscu.

### Kryteria odbioru

| Kryterium | Wynik | Jak sprawdzone |
|---|---|---|
| Pięć stron z menu i z adresu | spełnione | przeglądarka, tytuły kart „<Strona> · Chronicle of Hogwarts” |
| Kliknięcie domu bez przeładowania, wybór zostaje | spełnione | znacznik w `window` przetrwał przełączenia i przejścia |
| Dwie karty z różnymi motywami | spełnione | dwa konteksty |
| `?dom=ravenclaw` i `?dom=xyz` | spełnione | także pusty i `RAVENCLAW` dają Gryffindor |
| Nagłówek 76 px, jeden rząd przy 1280 px | spełnione | zmierzone |
| Uszkodzony JSON: plik i id | spełnione | `data/places.json, rekord "londyn": pole „lat” musi być liczbą` (`broken-home.png`); `/mapa` nie czyta jeszcze danych, więc tam komunikatu nie ma |
| `load_*` czyta z `KM_DATA_DIR` | spełnione | testy i aplikacja na podmienionej kopii |
| Testy kontrastu | spełnione | `test_theme.py` |
| `project()` | spełnione | `test_geo.py` |
| `route_km` | spełnione | `test_geo.py` |
| `AppTest` 5 stron | spełnione | `test_app.py` |
| `sort_key_pl`, `normalize`, `plural_pl` | spełnione | `test_ui.py` |
| `pick_list` z 300 wierszami | spełnione | mysz, strzałki, Home, End, Enter, spacja; wybrany wiersz widoczny, jeden przystanek Tab |

### Pozostałe sprawdzenia

- 40 świeżych zrzutów (5 stron × 4 motywy × 1280 i 1600 px), wszystkie ze `scrollWidth` równym szerokości okna, obejrzane na arkuszach `sheet-<strona>.png` (skala około 50%).
- Zasady wspólne: kolory 4 motywów, H1 44 px, stopka 12,5 px `ink2`, najmniejszy tekst 12,5 px, przy `reduce` zero animacji i przejść.
- Testy fundamentu: 200 passed.
- Konsola serwera: bez błędów i ostrzeżeń. Konsola przeglądarki: tylko znane 404 dla `/<strona>/_stcore/...`; w aplikacji testowej 404 fontu, co wynika z jej położenia. Żadnych żądań poza `localhost` (poza lokalnymi adresami `blob:`).
- Elementy z `km/ui.py` i `pick_list` sprawdzone w aplikacji testowej `ui_app.py` z folderu zrzutów.
- Procesy uruchomione przeze mnie na porcie 8521 zamknięte po id. Procesów na porcie 8522 nie ruszałem.

## Zmienione pliki

- `raporty/km-visual-qa-01-r1.md`
- `raporty/zrzuty/km-visual-qa-01-r1/` (zrzuty, skrypty, logi, kopia danych z uszkodzonym rekordem, folder tymczasowy pytest)

## Odstępstwa od specyfikacji

1. Do decyzji właściciela: na przyciskach domów obrys fokusu ma odstęp 5 px, a `zasady.md` §10 mówi 2 px (żeby nie zlewał się z obwódką aktywnego domu).

Kolor `on_dark` fokusu i kreska w menu, wcześniej wątpliwe, są teraz zgodne ze zmienioną specyfikacją.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak (nie sprawdzałem treści danych)

## Otwarte problemy

Brak błędów do poprawy.

Obserwacje bez oparcia w specyfikacji, nie liczę ich jako błędów:

- Przy 360 px link „Zaklęcia i eliksiry” jest o kilka pikseli szerszy niż miejsce na menu, więc z prawej strony obrys fokusu i koniec tekstu są ucięte (`narrow-focus-zaklecia-360.png`). Należy do przyjętego wąskiego menu.
- Każda zmiana domu dodaje wpis w historii przeglądarki. „Wstecz” po takiej zmianie raz nie zmienia niczego widocznego.
- Przy pierwszym wejściu przez około 50 ms widać elementy nagłówka bez stylów.
- Po Enter na linku innej strony `document.activeElement` to `body`. Następny Tab idzie do kolejnego linku, więc pozycja nie ginie.

### Niesprawdzone

- Działanie z czytnikiem ekranu (sprawdzone tylko atrybuty ARIA).
- Przeglądarki inne niż Chromium.
- Kolejność rysowania na stronie z wolną lub długą treścią (strony są puste).

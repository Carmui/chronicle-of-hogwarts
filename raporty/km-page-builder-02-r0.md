# km-page-builder, zadanie 02, runda r0

## Status

`gotowe z uwagami`: strona działa, a wszystkie kryteria odbioru są spełnione. Uwagi: jedna prośba o zmianę w `data/places.json` i kilka odstępstw opisanych niżej.

- **Testy strony i fundamentu na końcowym kodzie:** 257 passed (203 fundamentu, 54 w `tests/test_home.py`).
- **Pełny `pytest`:** 471 passed. Uruchomiony przed ostatnią poprawką, która zmieniła tylko kolor obrysu fokusu na mini mapie i dopisała sprawdzenie tego koloru w teście.
- **Konsola:** serwer na porcie 8511 bez błędów i ostrzeżeń. Testy strony kończą się błędem, gdy przeglądarka zgłosi błąd lub ostrzeżenie (poza wewnętrznymi adresami Streamlita `/_stcore/`, jak w testach innych stron). Proces zamknięty, aplikacja na 8501 działa dalej.
- **Zrzuty:** `raporty/zrzuty/km-page-builder-02-r0/`. Widok domyślny w 4 motywach przy 1280 i 1600 px obejrzałem w komplecie, `scrollWidth` jest równy szerokości okna. Stany dodatkowe (`filtr-fokus`, `wyniki`, `brak`, `fokus-mapa`, `fokus-koperta`) są w dwóch motywach, a obejrzałem każdy w co najmniej jednym. Zrzuty `waskie` pokazują okno 390 i 1000 px.

### Kryteria odbioru

- [x] Stosunek najgrubszego i najcieńszego grzbietu to 38:17 (pomiar w przeglądarce przy 1280 i 1600 px).
- [x] Wszystkie grzbiety mają 250 px wysokości.
- [x] Tom przetrwa przejście na Postacie i powrót, a liczby pod H1 zmieniają się po wyborze.
- [x] Półka działa samą klawiaturą: strzałki, Enter, Spacja, fokus zostaje na książce. Etykieta to np. „Czara Ognia, 37 rozdziałów”. Sprawdzony jest atrybut `aria-label`, nie prawdziwy czytnik ekranu.
- [x] Wysokość płynu jest proporcjonalna do punktów, a Gryffindor jest czerwony w 4 motywach.
- [x] Koperta prowadzi do quizu (mysz, Enter, Spacja).
- [x] „herm” pokazuje Hermionę, a wybór otwiera jej kartę.
- [x] Etykiety mini mapy nie nachodzą na siebie ani na punkty przy 1280 i 1600 px (pomiar w przeglądarce), a w obliczeniach także przy szerokościach mapy od 320 do 430 px.
- [x] Przy 1280 px nie ma poziomego przewijania. Sprawdzone też 390, 700, 900, 1279, 1439, 1440 i 1600 px.

Przejścia do Zaklęć i Mapy sprawdziłem po adresie w przeglądarce. `spell_id` sprawdza `AppTest`, a `place_id` `AppTest` z podstawionym wynikiem mapy, bo `AppTest` nie klika w komponenty v2.

## Zmienione pliki

- `views/home.py`
- `km/components/bookshelf.py` (nowy)
- `km/components/house_vials.py` (nowy)
- `km/components/envelope.py` (nowy)
- `km/components/mini_map.py` (nowy)
- `tests/test_home.py` (nowy)

`data/volumes.json` i `data/houses.json` nie wymagały zmian.

## Odstępstwa od specyfikacji

1. **Panel mapy ma 420 px poniżej 1440 px szerokości okna**, a 510 px od 1440 px. Przy 1280 px panel 510 px zostawiałby za mało miejsca na tytuł z wyszukiwarką i nazwy domów pod probówkami. Dwie karty mają wtedy równe szerokości zamiast 45/55.
2. **Rozjaśnione `t` na okładkach jest ograniczone kontrastem 4,5:1** (`zasady.md` §4). W Slytherinie i Hufflepuffie rozjaśnienie jest prawie niewidoczne, więc widać tam trzy odcienie. Kolejność odcieni to `t`, `dd`, rozjaśnione `t`, `d`, żeby podobne nie stały obok siebie.
3. **Półka nie jest rysowana od nowa przy każdym przebiegu**, tylko po zmianie tomów. Wybór zmienia atrybuty istniejących książek. Dzięki temu fokus zostaje, a książka wraca płynnie. Tak samo działa `pick_list`.
4. **Etykieta książki odmienia „rozdział”**: tom 3 ma „22 rozdziały”.
5. **Przy szerokości okna mniejszej niż ok. 760 px półka przewija się w poziomie w swoim polu**, żeby tytuły mieściły się na grzbietach. Strona się nie przewija.
6. **Wyniki wyszukiwania leżą nad półką** i nie przesuwają strony. Pojawiają się w trakcie pisania. Najpierw są nazwy ze słowem, które zaczyna się od zapytania.

## Prośby o zmiany w cudzych plikach

1. `data/places.json` (zadanie 05): wartości `label_side` i `label_dy`. Przy obecnych (`right`, 0) etykiety nachodzą na siebie i na punkty. Obejście: `place_labels()` w `km/components/mini_map.py` bierze wartości z danych, a gdy powodują kolizję, szuka innych. Po wpisaniu poniższych wartości funkcja zwróci dokładnie je (jest na to test).

   | id | `label_side` | `label_dy` |
   |---|---|---|
   | `londyn` | right | 0 |
   | `oksford` | right | -10 |
   | `lacock` | right | 14 |
   | `gloucester` | left | 0 |
   | `malham-cove` | right | 6 |
   | `goathland` | right | 0 |
   | `durham` | right | -6 |
   | `alnwick` | right | 0 |
   | `glenfinnan` | right | -6 |

   Wartości są dobrane do mini mapy (etykiety 12,5 px). Duża mapa ma etykiety 16 px i większą skalę, więc zadanie 05 musi je sprawdzić u siebie. `freshwater-west` nie jest na mini mapie, więc nie mam dla niego propozycji.

## Rekordy „do weryfikacji”

Wszystkie 7 tomów w `data/volumes.json` (tytuły i liczby rozdziałów), bez zmian względem fundamentu.

## Otwarte problemy

1. Przy filtrze tomu liczba zaklęć i eliksirów to 0, dopóki zadanie 04 nie uzupełni `uses_by_volume` i `volumes`. Logikę sprawdza test na własnych danych.
2. Pod H1 jest 10 miejsc na mapie, a panel pokazuje 9 miejsc trasy. Obie liczby są zgodne ze specyfikacją (Freshwater West jest poza trasą), ale użytkownik może zauważyć różnicę.

# km-visual-qa, zadanie 02, runda r1

## Status

`gotowe z uwagami`: wszystkie kryteria odbioru są spełnione, liczby w szufladach i wyszukiwarka zgadzają się z `data/*.json`. Znalazłem jeden drobny błąd, tylko w bardzo wąskim oknie (390 px).

Sprawdzony stan: HEAD 2585309, port 8511, Chromium przez Playwright. Zrzuty, skrypty i logi są w `raporty/zrzuty/km-visual-qa-02-r1/`. Zrzuty z `tools/screenshot.py` (4 motywy, 1280 i 1600 px) są świeże i obejrzałem wszystkie 8.

Testy `test_home`, `test_theme`, `test_data`, `test_geo`, `test_ui`, `test_app`: 282 passed. Konsola przeglądarki: brak błędów i ostrzeżeń. Konsola serwera: tylko komunikaty startowe. Mój proces Streamlita zamknąłem.

### Uwagi z poprzednich raportów

`km-visual-qa-02-r0`: nie było otwartych problemów. Pięć opisanych tam odstępstw występuje nadal (lista niżej).

`km-ux-critic-strony-r0`, uwagi dotyczące Strony głównej:

| Uwaga | Wynik |
|---|---|
| 2. Szuflada liczy eliksiry z tomu, a strona pokazuje wszystkie | naprawione: szafka przygasza naczynia spoza tomu (otwarty eliksir zostaje jasny). Przy tomie 5 jasna jest tylko Veritaserum, a szuflada liczy 24 = 23 zaklęcia + 1 eliksir |
| 3. „Filtrować cały dashboard” | naprawione: „Click a spine to see who and what appears in it.”, jeden wiersz przy 1280 px. Nowe zdanie jest powodem problemu 1 przy 390 px |
| 4. Pole wyszukiwania inne na Postaciach | naprawione: tam też jest pigułka z lupą |

### Kryteria odbioru

| Kryterium | Wynik | Pomiar |
|---|---|---|
| Stosunek grzbietów 38:17 (±2%) | spełnione | 2,234 do 2,237 przy 1280-1920 px (38/17 = 2,235) |
| Jednakowa wysokość grzbietów | spełnione | 197 px (wys. okna 880), 209,7 (911), 246,2 (1000), 268,3 (1080) |
| Tom przetrwa Postacie i powrót, liczby na szufladach się zmieniają | spełnione | powrót z Characters, Spells, Map i Sorting Hat oraz wstecz/dalej; tom zostaje także po zmianie motywu |
| Półka z klawiatury, etykiety dla czytnika | spełnione | jeden przystanek Tab, strzałki, Enter, Spacja; `aria-label` np. „Goblet of Fire, 37 chapters”. Prawdziwego czytnika ekranu nie uruchamiałem |
| Probówki proporcjonalne, Gryffindor czerwony w 4 motywach | spełnione | ta sama wysokość płynu na punkt dla wszystkich czterech przy każdym rozmiarze okna; `#A3262A` w 4 motywach |
| Szuflady, mysz i klawiatura | spełnione | 3 szuflady: klik, Enter, Spacja |
| Koperta prowadzi do quizu | spełnione | klik, Enter, Spacja |
| „herm” pokazuje Hermionę, wybór otwiera kartę | spełnione | myszą i klawiaturą; także „HERMIÓNE”; także przy włączonym filtrze domu na Postaciach |
| Etykiety mini mapy bez nachodzenia | spełnione | 0 kolizji (etykieta z etykietą i z punktem) przy 1280-1920 px i w wąskich oknach |
| Brak poziomego przewijania przy 1280 px | spełnione | `scroll_width` = 1280; także 390, 759, 899, 1000, 1279, 1366, 1440, 1600, 1920 |
| Brak pionowego przewijania od 1280×880, także z filtrem | spełnione | 1280×880, 1600×880, 1920×911 i 1600×1000 z każdym z 7 tomów; bez filtra także 1280×1000, 1440×880, 1920×1080 |

### Dane na stronie

| Tom | bez | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Postacie | 172 | 68 | 68 | 68 | 94 | 108 | 110 | 120 |
| Zaklęcia i eliksiry | 91 | 5 | 11 | 15 | 33 | 24 | 33 | 47 |

- Liczby w szufladach zgadzają się z przeliczeniem z `data/` przy każdym tomie, miejsc jest zawsze 9.
- Funkcję wyszukiwania sprawdziłem dla pełnej nazwy każdej z 263 pozycji, bez tomu i przy każdym z 7 tomów: 0 niezgodności (`s4_exhaustive.py`). W przeglądarce 48 zapytań, także przy każdym tomie: wyniki, limit 8 i komunikat o braku wyników zgodne.
- `finite-incantatem` wypada przy każdym tomie, a bez tomu jest znajdowane (zgodnie z założeniem).
- Wybór z listy otwiera właściwy wpis: postać spoza wybranego tomu (Xenophilius Lovegood przy tomie 1), zaklęcie i eliksir, także eliksir spoza tomu.

### Inne sprawdzone zachowania

- Otwarta książka ma 240 px (1280), 264 px (1600) i 316 px (1920), pozostałe zwężają się proporcjonalnie, listwa nie zmienia położenia. Klik w książkę i w krzyżyk zdejmuje filtr.
- Wysunięcie książki 6 px (150 ms), szuflady 12 px (180 ms), otwieranie 300 ms. Przy `prefers-reduced-motion: reduce` przejścia trwają 0 s.
- Punkty i wiersze mini mapy otwierają Mapę (klik, Enter, Spacja); wybrane miejsce jest zaznaczone (Goathland).
- Fokus jest widoczny na książkach, szufladach, pieczęci, punktach, wierszach, wynikach, polu szukania i w nagłówku. Najmniejszy tekst ma 12,5 px.

## Zmienione pliki

Tylko `raporty/km-visual-qa-02-r1.md` i folder `raporty/zrzuty/km-visual-qa-02-r1/`.

## Odstępstwa od specyfikacji

Bez zmian od r0, żadnego nie zgłaszam jako błędu do poprawy.

1. Panel mapy ma 420 px poniżej 1440 px szerokości, a 510 px od 1440 px.
2. Okładki w Slytherinie i Hufflepuffie wyglądają jak 3 odcienie zamiast 4 (`rgb(31,122,85)` i `rgb(33,123,87)`; `rgb(143,96,0)` i `rgb(145,99,5)`).
3. Obrys fokusu szuflad ma kolor `on_dark`, choć szuflady są drewniane.
4. Probówki mają ok. 40 px szerokości przy wysokości okna 880 (52 px przy 1000, 58 px przy 1080).
5. Przy 390 px półka przewija się w poziomie w swoim polu (730 px treści w 360 px).

## Prośby o zmiany w cudzych plikach

Poprawka problemu 1 należy do właściciela `views/home.py` (etap 02).

## Rekordy „do weryfikacji”

brak (nie weryfikowałem faktów; to nie należy do tego zadania)

## Otwarte problemy

### 1. drobny: przy 390 px grzbiety zasłaniają ostatni wiersz podpowiedzi

- **Miejsce:** Strona główna, każdy motyw (mierzone w Gryffindorze), okno 390 px, bez wybranego tomu.
- **Specyfikacja:** `spec/02`, „Lewa kolumna”, p. 2: pod H1 stoi podpowiedź, a pod nią półka.
- **Jest:** zdanie łamie się na 3 wiersze (72 px), a wiersz ma stałą wysokość 38 px. Tekst sięga do y = 392, grzbiety zaczynają się na y = 370, więc nachodzą na niego o 22 px. Przy 600 px (2 wiersze) i szerzej oraz z wybranym tomem nie nachodzą. W r0, z polskim zdaniem na 2 wiersze, problemu nie było.
- **Kroki:** otworzyć Home w oknie o szerokości 390 px.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-02-r1/nakladanie-390.png`, `waskie-390x844.png`.
- **Plik:** `views/home.py`, reguła `.st-key-ho_shelf_top` (`height: 38px`), np. poniżej 900 px wysokość automatyczna.

# km-visual-qa, zadanie 02, runda r0

## Status

`gotowe z uwagami`: nie znalazłem błędów do poprawy. Wszystkie kryteria odbioru są spełnione. Uwagi dotyczą tylko odstępstw od specyfikacji opisanych niżej.

Sprawdzony stan: HEAD 7c0f113, port 8602, Chromium przez Playwright. Zrzuty i skrypty są w `raporty/zrzuty/km-visual-qa-02-r0/`. Zrzuty z `tools/screenshot.py` (4 motywy, 1280 i 1600 px) są świeże i obejrzałem wszystkie 8.

Testy `test_home`, `test_theme`, `test_data`, `test_geo`, `test_ui`, `test_app`: 280 passed. Konsola przeglądarki w moich skryptach: brak błędów i ostrzeżeń. Konsola serwera: tylko komunikaty startowe Streamlita. Mój proces Streamlita zamknąłem.

### Kryteria odbioru

| Kryterium | Wynik | Pomiar |
|---|---|---|
| Stosunek grzbietów 38:17 (±2%) | spełnione | 2,234 do 2,237 przy szerokościach 1280, 1440, 1600 i 1920 (38/17 = 2,235) |
| Jednakowa wysokość grzbietów | spełnione | 197 px (wys. okna 880), 209,7 (911), 246,2 (1000), 268,3 (1080) |
| Tom przetrwa Postacie i powrót, liczby na szufladach się zmieniają | spełnione | liczby dla tomów 1-7 zgodne z przeliczeniem z `data/`, miejsca stale 9 |
| Półka z klawiatury, etykiety dla czytnika | spełnione | jeden przystanek Tab, strzałki, Enter, Spacja, fokus zostaje; sprawdzony `aria-label`, prawdziwego czytnika ekranu nie uruchamiałem |
| Probówki proporcjonalne, Gryffindor czerwony w 4 motywach | spełnione | płyn 0,358 jednostki na punkt dla wszystkich; `#A3262A` w 4 motywach |
| Szuflady, mysz i klawiatura | spełnione | 3 szuflady: klik, Enter, Spacja |
| Koperta prowadzi do quizu | spełnione | klik, Enter, Spacja |
| „herm” pokazuje Hermionę, wybór otwiera kartę | spełnione | także „HERMIÓNA”; wybór innej osoby („luna”) otwiera jej kartę |
| Etykiety mini mapy bez nachodzenia | spełnione | 0 kolizji (etykieta z etykietą i z punktem) przy 1280-1920 px |
| Brak poziomego przewijania przy 1280 px | spełnione | `scroll_width` = 1280; także 390, 759, 899, 1000, 1279, 1366, 1440, 1600, 1920 |
| Brak pionowego przewijania od 1280×880, także z filtrem | spełnione | 1280×880, 1600×880 i 1920×911 z każdym z 7 tomów; bez filtra także 1280×1000, 1440×880, 1600×1000, 1920×1080 |

Przy 1366×768 i 1280×879 strona przewija się do 880 px, a poniżej 1280 px panel przechodzi pod treść. Obie rzeczy są zgodne ze specyfikacją.

### Inne sprawdzone zachowania

- Otwarta książka ma 240 px (1280), 264 px (1600) i 316 px (1920). Pozostałe zwężają się proporcjonalnie, a listwa półki nie zmienia położenia. Klik w książkę i w krzyżyk zdejmuje filtr, klik w inny grzbiet otwiera nowy.
- Wysunięcie książki 6 px (150 ms), szuflady 12 px (180 ms), otwieranie 300 ms. Przy `prefers-reduced-motion: reduce` czas przejść wynosi 0 s.
- Wyszukiwarka: najwyżej 8 wyników z plakietkami typu, komunikat o braku wyników, przy tomie 1 brak „Expecto Patronum”, a eliksiry i postacie spoza tomu nadal są znajdowane. Wybór zaklęcia i eliksiru otwiera właściwy wpis, także z klawiatury (Tab i Enter).
- Punkt i wiersz mini mapy otwierają Mapę z wybranym miejscem (Oksford, Goathland); klik, Enter i Spacja zmieniają stronę.
- Zmiana domu przy aktywnym filtrze zachowuje tom i przemalowuje półkę oraz pieczęć.
- Fokus jest widoczny na książkach, szufladach, pieczęci, punktach, wierszach, wynikach i nawigacji. Najmniejszy tekst na stronie ma 12,5 px.

## Zmienione pliki

Tylko `raporty/km-visual-qa-02-r0.md` i folder `raporty/zrzuty/km-visual-qa-02-r0/`.

## Odstępstwa od specyfikacji

Żadnego nie zgłaszam jako błędu do poprawy.

1. **Panel mapy ma 420 px poniżej 1440 px szerokości** (przy 1280 px), a 510 px od 1440 px. Specyfikacja podaje 510 px w układzie dla 1600 px. Opisane przez budowniczego.
2. **Okładki w Slytherinie i Hufflepuffie wyglądają jak 3 odcienie zamiast 4**: `t` i rozjaśnione `t` to `rgb(31,122,85)` i `rgb(33,123,87)` oraz `rgb(143,96,0)` i `rgb(145,99,5)`. Powodem jest wymóg kontrastu tytułu. Opisane przez budowniczego.
3. **Obrys fokusu szuflad ma kolor `on_dark`**, choć `zasady.md` §10 przewiduje go dla tła `d` i `dd`, a szuflady są drewniane. Obrys jest dobrze widoczny (`fokus-drawer-0.png`).
4. **Probówki mają ok. 40 px szerokości przy wysokości okna 880** (52 px przy 1000, 58 px przy 1080). Wynika to ze stałych proporcji, których wymaga ta sama sekcja specyfikacji.
5. **Przy 390 px półka przewija się w poziomie w swoim polu** (730 px treści w 360 px). Strona się nie przewija. Opisane przez budowniczego.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak (nie weryfikowałem danych; to nie należy do tego zadania)

## Otwarte problemy

brak

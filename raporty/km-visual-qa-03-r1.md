# km-visual-qa, zadanie 03 (Postacie), runda r1

## Status

`gotowe z uwagami`. Strona działa, a wszystkie kryteria odbioru są spełnione. Zostają 2 problemy: 1 ważny (obrys fokusu linku źródła) i 1 drobny (książka tomu przy 1279 px, z r0).

- Zrzuty: `raporty/zrzuty/km-visual-qa-03-r1/`. 4 motywy × 1280 i 1600 px (`characters-<dom>-<szerokość>.png`), świeże i obejrzane, `scrollWidth` równy szerokości okna.
- Stany: `stan-*`, `karta-*`, `kolizja-*`, `waskie-*`. Skrypty pomocnicze leżą w tym samym folderze.
- Przebieg po wszystkich 172 postaciach przy 1280×880, 1920×911, 1280×1000 i 1600×1000: brak przewijania strony (także przy opisie relacji), karta kończy się równo z listą i mieści treść, etykiety w sieci nie są ucięte i nie nachodzą na linie, koła, znaczki ani siebie.
- Testy: `tests/test_characters.py` i testy fundamentu, 481 passed.
- Konsola serwera: bez błędów i ostrzeżeń. Konsola przeglądarki: tylko 404 na `/characters/_stcore/health` i `/characters/_stcore/host-config`. Brak żądań na zewnątrz.
- Proces Streamlita na porcie 8512 uruchomiony przeze mnie jest zamknięty. Port 8501 nietknięty.

### Uwagi z poprzednich raportów

| Uwaga | Wynik |
|---|---|
| visual-qa r0 nr 1: część krzyżyka nie reaguje | naprawione (10 punktów krzyżyka przy 1280 i 1600 px zamyka tom) |
| visual-qa r0 nr 2: „Tom” ma 12 px | naprawione („Book” ma 12,5 px) |
| visual-qa r0 nr 3: książka ściśnięta przy 1279 px | **nadal występuje** (problem 2) |
| ux-critic nr 1: opisy relacji bez podmiotu | naprawione: trzy przytoczone przykłady mają imiona; zdania w `relations.json` bez imienia jednej lub obu osób przejrzałem i nie znalazłem dwuznacznych (ocena z lektury, nie pomiar) |
| ux-critic nr 4: inne pole wyszukiwania | naprawione (pigułka 999 px z lupą) |
| ux-critic nr 7: po quizie otwarta osoba z innego domu | naprawione (wybrany Draco, wynik Gryffindor: otwiera się Aberforth Dumbledore, zaznaczony na liście; osoba z domu z wyniku zostaje) |

Pozostałe uwagi ux-critic nie dotyczą strony Postacie.

### Kryteria odbioru

| Kryterium | Wynik |
|---|---|
| Lista, sieć i karta pokazują tę samą osobę | spełnione (172 postacie z listy, klikanie sieci, klawiatura) |
| Harry → Hermiona → Draco samym klikaniem w sieć | spełnione (koło; osobno etykieta i znaczek) |
| Osoba z najmniejszą liczbą relacji i z 12 wygląda poprawnie | spełnione (Flitwick ma 2, to dziś minimum; Percy i Arthur mają 12) |
| Ponad 12 relacji: widać 12 i napis o ukrytych | spełnione (16 postaci; Harry: „77 weaker relationships hidden”) |
| Ta sama osoba daje identyczne współrzędne | spełnione (test i przeglądarka) |
| Typ relacji czytelny w odcieniach szarości | spełnione (`stan-szarosc.png`) |
| Etykiety nie przecinają linii ani etykiet | spełnione (pomiar dla 172 postaci) |
| Od 1280×880 brak pionowego przewijania | spełnione |
| Test: relacje wskazują istniejące postacie, para raz | spełnione (pytest) |
| Test: co najmniej 100 postaci, każda ma relację | spełnione (172 postacie, 598 relacji) |
| Skala: 300 postaci i 600 relacji | spełnione (pytest) |

### Pozostałe sprawdzenia

- Podpis źródła: u wszystkich 172 osób adres zgodny z `source`, `target="_blank"`, `rel="noopener noreferrer"`, tekst 12,5 px, 26 px nad dołem karty. Kolor `on_dark` na `d`/`dd`, podkreślenie. Linku nie otwierałem.
- Karta: najdłuższe (11 wierszy) i najkrótsze (1–2 wiersze) mieszczą się. Wiersz z jedną linią ma od 30 do 50 px. Wiersze łamane na 2–3 linie mają do 85 px. Kwadraty tomów i ich `aria-label` zgodne z danymi.
- Pomiar prostokątów pokazał styk znaczków i kół u 22 postaci. Pomiar po okręgach na świeżej stronie nie potwierdził żadnego nachodzenia, więc to nie błąd.
- Filtry domów 39 / 25 / 18 / 11 zgodnie z danymi, wyszukiwarka, pusta lista, „Clear filters”, kolejność alfabetyczna, powrót z innej strony, zmiana motywu, `?house=zly-klucz`.
- Filtr tomu 1–7: 68, 68, 68, 94, 108, 110, 120 osób, zgodnie z danymi.
- Klawiatura: nagłówek, pigułki, pole, lista (strzałki, Home, End, Enter), koła sieci (Enter i spacja), link źródła.
- Najechanie przygasza resztę do 0,25 i pokazuje opis. `prefers-reduced-motion`: przejścia 0 s.
- Układ przy 1920, 1536, 1535, 1440, 1439, 1280, 1279, 1000, 999, 900, 899 i 700 px zgodny ze specyfikacją, bez poziomego przewijania.

## Zmienione pliki

`raporty/km-visual-qa-03-r1.md` i `raporty/zrzuty/km-visual-qa-03-r1/`.

## Odstępstwa od specyfikacji

Tylko te z sekcji „Otwarte problemy”.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak (tester nie zmienia danych)

## Otwarte problemy

### 1. ważny: obrys fokusu linku „Harry Potter Wiki (Fandom)” ma kolor `t` zamiast `on_dark`

- Miejsce: Postacie, dół karty, wszystkie 4 motywy, 1280×880 i 1600×1000.
- Specyfikacja: `spec/zasady.md` §10: „Na ciemnym tle (`d`, `dd`) obrys ma kolor `on_dark`”.
- Jest: `outline 2px solid` w kolorze `t` (odstęp 2 px). Kontrast obrysu z tłem `dd` / `d`: Gryffindor 2,28 / 1,71, Slytherin 2,88 / 1,94, Ravenclaw 2,64 / 1,93, Hufflepuff 3,11 / 2,29. Przy Gryffindorze obrys ledwo widać.
- Powtórzenie: otwórz „Characters”, przejdź klawiszem Tab za ostatnie koło sieci na link, odczytaj `outline-color` (powtórzone na świeżej stronie w każdym motywie).
- Zrzut: `raporty/zrzuty/km-visual-qa-03-r1/stan-fokus-link-gryffindor.png` (oraz `-slytherin`, `-ravenclaw`, `-hufflepuff`).
- Plik: `km/components/character_card.py` (reguła `.ch-source a:focus-visible` przegrywa z `outline: ... !important` z `km/theme.py`, linie 197–198).

### 2. drobny: przy 1279 px książka tomu jest ściśnięta (z r0)

- Miejsce: Postacie z filtrem tomu, okno 1279 px (poniżej bazowej szerokości).
- Specyfikacja: `spec/03-postacie.md`, „Zachowanie strony”: książka 204×84 px.
- Jest: 195×84 px. Od 1280 px ma 204×84.
- Powtórzenie: okno 1279×900, wybierz tom 7 na stronie głównej, przejdź do „Characters”, zmierz `.st-key-ch_volume`.
- Zrzut: `raporty/zrzuty/km-visual-qa-03-r1/stan-tom7-1279x900.png`
- Plik: `views/characters.py`

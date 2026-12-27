# km-visual-qa, zadanie 06 (Tiara Przydziału, „Sorting Hat”), runda r1

## Status

`gotowe z uwagami`: wszystkie trzy uwagi z r0 są naprawione, a quiz działa zgodnie ze specyfikacją. Zostaje jeden drobny błąd: etykieta „Ambition” na radarze ma ucięty lewy brzeg litery „A”.

Sprawdzony stan: HEAD `2585309`, port 8515. Testy `test_quiz`, `test_theme`, `test_data`, `test_geo`, `test_ui`, `test_app`: **251 passed**.

### Uwagi z poprzednich raportów

| Uwaga | Wynik | Pomiar |
|---|---|---|
| visual-qa r0, problem 1: wysokość kolumn pytania przy 900 px do ok. 1150 px zależała od pytania | naprawione | pytania 1-7: 690 px przy 900 i 959 px, 600 px przy 960, 1024, 1100 i 1199 px, 584 px od 1200 px; kolumny zaczynają i kończą się równo |
| ux-critic r0, uwaga 6: pusty ekran startowy | naprawione | karta 584 px (y 225-809) przy szerokościach od 900 px, treść na środku |
| ux-critic r0, uwaga 7: „See characters from your house” otwierał osobę z innego domu | naprawione | otwarta zostaje osoba z domu (Harry dla Gryffindoru), a inaczej pierwsza alfabetycznie: Alecto Carrow, Anthony Goldstein, Cedric Diggory |

### Kryteria odbioru (`spec/06`)

| Kryterium | Wynik | Jak sprawdzone |
|---|---|---|
| Każdy z czterech domów da się uzyskać | spełnione | pełny quiz w przeglądarce dla każdego domu przy 1280 i 1600 px (zwycięzca 67%, suma 100); testy |
| Testy: obie reguły remisu, zmiana odpowiedzi, suma 100 | spełnione | `tests/test_quiz.py` przechodzi; w przeglądarce zmiana odpowiedzi zmienia profil (Wisdom 17% → 33%), a przywrócenie go cofa |
| Przejście na inną stronę i powrót nie kasuje odpowiedzi | spełnione | Home, Characters, Spells & Potions, Map of Places: „Back to question 4”, odpowiedzi 1-3 zachowane; także „Wstecz” przeglądarki i zmiana motywu w trakcie quizu |
| Motyw zmienia się dopiero na ekranie wyniku | spełnione | w pytaniach 1-7 motyw wejściowy (inny niż wynik), na wyniku motyw domu |
| Cały quiz da się przejść samą klawiaturą | spełnione | Tab, Shift+Tab, Enter, Spacja, strzałki z zawijaniem, „Back”, „Start again” |
| „Zobacz postacie z twojego domu” otwiera Postacie z filtrem | spełnione | dla czterech domów aktywna pigułka i lista tylko z tego domu |

### Pozostałe sprawdzenia

- **Zrzuty:** start, pytanie 1 bez odpowiedzi, pytania 1-7 i wynik, 4 motywy przy 1280 i 1600 px, obejrzane wszystkie (pytania i wyniki na arkuszach 2×2).
- **Dopasowanie do okna:** 1280×880, 1280×1000, 1600×1000 i 1920×911 bez przewijania w pionie i poziomie. Od 800 px wzwyż brak poziomego przewijania.
- **Angielskie teksty:** wszystkie pytania i odpowiedzi mieszczą się w kartach przy każdej sprawdzonej szerokości (800-1920 px).
- **Ekran startowy i pytanie:** wartości ze specyfikacji zmierzone i zgodne (H1 44 px, koła 88 i 52 px, karta pytania promień 20 px i padding 40 px, pasek 8 px z `aria-valuenow`, pytanie Gelasio 700 35 px w `d`, odstęp kart 16 px, karta wybrana `#FFF6E0` z obramowaniem 2 px `t`, prawa kolumna 390 px, karty bez ikon).
- **Wynik:** nazwa 44 px w `t`, ikona 64 px, trzy kolumny z kreską 2 px, paski w `c` malejąco, karta radaru równa karcie wyniku (584-610 px od 1280 px). Opis pod H1 znika po zmianie motywu na inny.
- **Napięcie:** widoczne od 191 do 1695 ms, przy `prefers-reduced-motion` pominięte, po powrocie na wynik się nie powtarza; nowy motyw nie był widoczny przed zasłoną.
- **Od nowa:** „Start again” w trakcie quizu i na wyniku czyści odpowiedzi, motyw zostaje.
- **Fokus:** obrys 2 px w `t` z odstępem 2 px na kartach i przyciskach.
- **Rozmiary tekstu:** nic widocznego poniżej 12,5 px.
- **Konsola serwera:** bez błędów i ostrzeżeń.
- **Konsola przeglądarki:** tylko 404 dla `/sorting-hat/_stcore/health` i `/sorting-hat/_stcore/host-config`, czyli zapytania samego Streamlita przy wejściu prosto na podstronę (tak samo jak w r0).

### Zrzuty

`raporty/zrzuty/km-visual-qa-06-r1/`: `sorting-hat-<dom>-<szerokość>.png` (start), `q1empty|q1…q7-<dom>-<szerokość>.png`, `result-<dom>-<szerokość>.png`, `sheet-*.png` (arkusze), `focus-*.png`, `resume-1600.png`, `characters-after-<dom>.png`, logi `flow-*.log` i `nav-*.log`.

Procesy Streamlita na porcie 8515 zamknięte.

## Zmienione pliki

Tylko ten raport i folder `raporty/zrzuty/km-visual-qa-06-r1/`.

## Odstępstwa od specyfikacji

Jedno, opisane w „Otwarte problemy”.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak

## Otwarte problemy

### 1. drobny: etykieta „Ambition” na radarze jest ucięta z lewej

- **Miejsce:** Sorting Hat, ekran pytania i wynik, karta profilu; wszystkie motywy i szerokości od 900 px (prawa kolumna ma zawsze 390 px).
- **Specyfikacja:** `spec/06`, „Ekran 2: pytanie”, „Prawa kolumna”: radar z osiami Odwaga, Wiedza, Lojalność, Ambicja (i „Ekran 3”: radar jak wyżej). Nazwy osi powinny być widoczne w całości.
- **Jest:** napis zaczyna się 2,5 px przed lewą krawędzią SVG wykresu (x 1192,5 wobec 1195 przy 1600 px; 872,5 wobec 875 przy 1280 px), a SVG ma `overflow: hidden`, więc lewa noga litery „A” jest ścięta. Na wyniku położenie jest takie samo (x 1192,5 wobec 1195). Błąd przyszedł z angielską nazwą, dłuższą niż „Ambicja”.
- **Kroki:** otworzyć `/sorting-hat?house=gryffindor`, „Begin”, powiększyć lewą etykietę radaru. Powtórzone na świeżych stronach przy 1280 i 1600 px.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-06-r1/ambition-1600.png`, `ambition-result-1600.png` (powiększenie ×6), `radar-900.png`, `radar-1600.png`.
- **Prawdopodobny plik:** `views/quiz.py`, `radar_figure` (marginesy boczne 72 px).

### Niepewne i niesprawdzone

- Czytnika ekranu nie sprawdzałem.
- Po „Meet your house” fokus klawiatury trafia na `body` (jak w r0). Specyfikacja tego nie rozstrzyga, a Tab prowadzi do przycisków wyniku.

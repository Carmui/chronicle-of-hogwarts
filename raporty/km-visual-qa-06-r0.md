# km-visual-qa, zadanie 06 (Tiara Przydziału), runda r0

## Status

`gotowe z uwagami`: w oknach od 1280 px wszystko działa i jest zgodne ze specyfikacją. Jeden błąd dotyczy wysokości kolumn pytania przy szerokościach od 900 px do około 1100-1150 px.

Sprawdzony stan: HEAD `7c0f113`, port 8606. Testy `test_quiz`, `test_theme`, `test_data`, `test_geo`, `test_ui`, `test_app`: **246 passed**.

### Kryteria odbioru (`spec/06`)

| Kryterium | Wynik | Jak sprawdzone |
|---|---|---|
| Każdy z czterech domów da się uzyskać | spełnione | przeglądarka, pełny quiz dla każdego domu (zwycięzca 67%); testy |
| Testy: obie reguły remisu, zmiana odpowiedzi, suma 100 | spełnione | `tests/test_quiz.py` przechodzi; w przeglądarce zmiana odpowiedzi zmienia profil i po przywróceniu wraca |
| Przejście na inną stronę i powrót nie kasuje odpowiedzi | spełnione | Postacie, Strona główna, Zaklęcia, Mapa i „Wstecz” przeglądarki: „Wróć do pytania N”, odpowiedzi 1-3 zachowane |
| Motyw zmienia się dopiero na ekranie wyniku | spełnione | przy `?dom=gryffindor` i odpowiedziach dla Slytherinu `--km-t` to `#A3262A` w pytaniach 1-7, a `#1F7A55` na wyniku |
| Cały quiz da się przejść samą klawiaturą | spełnione | Tab, Enter, Spacja, strzałki (także zawijanie), Shift+Tab, „Wstecz” |
| „Zobacz postacie z twojego domu” otwiera Postacie z filtrem | spełnione | `/postacie?dom=slytherin`, aktywna pigułka Slytherin, na widocznej liście tylko Slytherin |

### Pozostałe sprawdzenia

- **Dopasowanie do okna:** 1280×880, 1280×1000, 1600×1000 i 1920×911: start, start w toku (1280×880 i 1920×911 także), pytania 1-7 i wynik czterech domów mieszczą się bez przewijania w pionie i w poziomie. Karta pytania i prawa kolumna mają 584 px (y 225-809). Karta wyniku i radar mają równą wysokość 584-610 px (dół najwyżej 835 px).
- **Ekran startowy:** koła 88 px i 52 px w kolorach `c`, nazwy 600 16 px, karta `card` z promieniem 20 px, teksty zgodne.
- **Pytanie:** „Pytanie N z 7” 600 15 px, pasek 8 px z `aria-valuenow`, tekst Gelasio 700 35 px w `d`, karty w `radiogroup` z `aria-checked` i bez ikon, odstęp 16 px, „Wstecz” w `ink2` i nieobecne przy pytaniu 1, przycisk główny nieaktywny przed wyborem.
- **Wynik:** nazwa 44 px w `t` nowego motywu, trzy kolumny z kreską 2 px, paski w `c` malejąco z sumą 100.
- **Napięcie:** 1,5 s (od 141 do 1642 ms po naciśnięciu), zasłania nagłówek; w żadnej zmierzonej klatce nowy motyw nie był widoczny bez zasłony; tylko przy pierwszym wejściu. Przy `prefers-reduced-motion` pominięte.
- **Fokus:** obrys 2 px w `t` z odstępem 2 px na kartach, „Zaczynamy”, „Następne pytanie”, „Wstecz” i przyciskach wyniku.
- **Rozmiary tekstu:** nic widocznego poniżej 12,5 px (jedyny wyjątek to ukryty odnośnik Streamlita „Skip to main content”).
- **Poniżej 900 px** (800 i 899 px): kolumny układają się jedna pod drugą, opisy wyniku też.
- **Konsola serwera:** bez błędów i ostrzeżeń.
- **Konsola przeglądarki:** tylko 404 dla `/tiara/_stcore/health` i `/tiara/_stcore/host-config`. To zapytania samego Streamlita przy wejściu prosto na podstronę, nie kod strony.

### Zrzuty

`raporty/zrzuty/km-visual-qa-06-r0/`: `tiara-<dom>-<szerokość>.png` (start), `q1|q4|q7-<dom>-<szerokość>.png`, `wynik-<dom>-<szerokość>.png` przy 1280 i 1600 px (obejrzane wszystkie). Pozostałe zrzuty (880/911, napięcie, fokus, wąskie okna) są pomocnicze i obejrzane wyrywkowo; okna 1280×880 i 1920×911 sprawdzone pomiarem dla wszystkich etapów.

Proces Streamlita na porcie 8606 zamknięty.

## Zmienione pliki

Tylko ten raport i folder `raporty/zrzuty/km-visual-qa-06-r0/` (zrzuty, skrypty, pomiary, logi serwera).

## Odstępstwa od specyfikacji

Jedno, opisane w „Otwarte problemy”. Poza tym na ekranie wyniku są opis pod H1 i nagłówki „Dopasowanie do domów” oraz „Twój profil”, których `spec/06` nie nazywa (opisane już przez budowniczego, strona zaakceptowana przez właściciela; nie liczę ich jako błędu).

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak

## Otwarte problemy

### 1. ważny: wysokość kolumn pytania zależy od pytania przy 900 px do około 1100-1150 px

- **Miejsce:** Tiara, ekran pytania, każdy motyw (mierzone w Gryffindorze), szerokość okna od 900 px.
- **Specyfikacja:** `spec/06`, „Ekran 2: pytanie”: „Od 900 px szerokości obie kolumny zaczynają się i kończą na tej samej wysokości, jednakowej dla wszystkich pytań (584 px)”.
- **Jest:** kolumny zaczynają i kończą się równo, ale wysokość nie jest stała i nie wynosi 584 px, więc układ zmienia wysokość między pytaniami.

| Szerokość | Najniższe pytanie | Najwyższe pytanie |
|---|---|---|
| 900 px | 662 px (pyt. 7) | 838 px (pyt. 2 i 6) |
| 960 px | 618 px | 750 px (pyt. 2) |
| 1024 px | 584 px (pyt. 7) | 661 px |
| 1100 px | 584 px | 627 px (pyt. 2) |
| 1200 px | 584 px | 584 px |

  Przy 1150-1199 px sprawdzone pytania 1-3 mają 584 px. W oknach od 1280 px problemu nie ma.
- **Kroki:** otworzyć `/tiara?dom=gryffindor` w oknie 900×1000, „Zaczynamy”, porównać wysokość karty w pytaniu 1 (750 px) i 2 (838 px). Powtórzone na świeżej stronie.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-06-r0/blad1-q2-900.png` (porównanie: `blad1-q1-900.png`).
- **Prawdopodobny plik:** `views/quiz.py` (`.st-key-qu_layout` ma tylko `min-height: 584px`; przy stałej prawej kolumnie 390 px karta pytania ma przy 900 px 406 px szerokości i tekst 35 px się łamie).

### Niepewne i niesprawdzone

- Czytnika ekranu nie sprawdzałem.
- Po „Poznaj swój dom” fokus klawiatury trafia na `body`. Specyfikacja tego nie rozstrzyga, a Tab prowadzi dalej do przycisków wyniku.

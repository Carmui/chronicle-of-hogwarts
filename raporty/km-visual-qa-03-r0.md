# km-visual-qa, zadanie 03 (Postacie), runda r0

## Status

`gotowe z uwagami`. Strona działa zgodnie ze specyfikacją, a wszystkie kryteria odbioru są spełnione. Zostają 3 drobne problemy.

- Zrzuty: `raporty/zrzuty/km-visual-qa-03-r0/`. 4 motywy × 1280 i 1600 px (`postacie-<dom>-<szerokość>.png`), wszystkie świeże i obejrzane, `scrollWidth` równy szerokości okna.
- Stany: `stan-najechanie`, `stan-pusta-lista`, `stan-tom1-1280x880`, `stan-fokus-tom`, `stan-fokus-nawigacja`, `stan-fokus-pole`, `stan-szarosc`, `waskie-1279`, `waskie-700`, `osoba-*`.
- Przebieg po wszystkich 100 postaciach przy 1280×880, 1920×911, 1280×1000 i 1600×1000: brak przewijania strony w pionie i poziomie (także przy opisie relacji pod siecią), treść mieści się na karcie, etykiety w sieci nie są ucięte i nie przecinają linii, kół ani siebie, karta kończy się równo z listą.
- Testy: `tests/test_characters.py` i testy fundamentu, 406 passed.
- Konsola serwera: bez błędów i ostrzeżeń. Konsola przeglądarki: tylko 404 na wewnętrznych adresach Streamlita `/postacie/_stcore/health` i `/postacie/_stcore/host-config`. Brak żądań na zewnątrz.
- Proces Streamlita na porcie 8603 uruchomiony przeze mnie jest zamknięty.
- Folder zrzutów w trakcie pracy nazywał się `km-ui-tester-03-r0`, na końcu zmieniłem mu nazwę na zgodną z raportem. Skrypty pomocnicze liczą ścieżki od własnego położenia.

### Kryteria odbioru

| Kryterium | Wynik |
|---|---|
| Lista, sieć i karta pokazują tę samą osobę | spełnione (klikanie listy dla 100 postaci, klikanie sieci, klawiatura) |
| Hermiona → Harry → Draco samym klikaniem w sieć | spełnione (koło; osobno sprawdzone etykieta i znaczek) |
| Osoba z 1 i z 12 relacjami wygląda poprawnie | spełnione (Flitwick ma 1; nikt nie ma dokładnie 12 w danych, więc 12 węzłów sprawdzone na Harrym i Hermionie) |
| Ponad 12 relacji: widać 12 i napis o ukrytych | spełnione (9 postaci; Harry: „Ukryto 53 słabsze relacje”) |
| Ta sama osoba daje identyczne współrzędne | spełnione (test i przeglądarka) |
| Typ relacji czytelny w odcieniach szarości | spełnione (`stan-szarosc.png`) |
| Etykiety nie przecinają linii ani etykiet | spełnione (pomiar dla 100 postaci) |
| Od 1280×880 brak pionowego przewijania | spełnione |
| Test: relacje wskazują istniejące postacie, para raz | spełnione (pytest) |
| Test: co najmniej 100 postaci, każda ma relację | spełnione (100) |
| Skala: 300 postaci i 600 relacji | spełnione (pytest) |

### Pozostałe sprawdzenia

- Filtry domów (34 / 13 / 9 / 4 osoby, zgodnie z danymi), wyszukiwarka (wielkość liter, polskie znaki), pusta lista i „Wyczyść filtry” (czyści dom, pole i tom): działa.
- Filtr tomu ustawiany na stronie głównej, tomy 1–7: liczby na liście zgodne z danymi, książka 204×84 przy 1280–1920 px, układ się nie przesuwa, zamknięcie myszą i klawiaturą działa.
- Powrót z innej strony i zmiana motywu zachowują osobę i filtr domu. `?dom=zly-klucz` daje Gryffindor bez komunikatu.
- Klawiatura: pigułki, pole, lista (jeden przystanek, strzałki, Home, End, Enter), koła sieci w kolejności rozkładu (Enter i spacja). Fokus jest widoczny na wszystkich kontrolkach strony.
- Najechanie i fokus na kole: reszta przygasa do 0,25, pod siecią jest opis.
- Układ kolumn przy progach 1536, 1535, 1440, 1439, 1280, 1279, 1000, 999, 900 i 899 px zgodny ze specyfikacją, bez poziomego przewijania.
- Kolory, wymiary kół, linii, znaczków, karty i kwadratów tomów zgodne. Przy `prefers-reduced-motion` przejścia mają 0 s.
- Wiersze karty z jedną linią tekstu mają najwyżej 50 px. Wyższe (do 86 px) tylko tam, gdzie wartość łamie się na 2–4 linie.

## Zmienione pliki

`raporty/km-visual-qa-03-r0.md` i `raporty/zrzuty/km-visual-qa-03-r0/` (zrzuty i skrypty pomocnicze).

## Odstępstwa od specyfikacji

Tylko te z sekcji „Otwarte problemy”.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak (tester nie zmienia danych)

## Otwarte problemy

### 1. drobny: część krzyżyka na książce tomu nie reaguje na kliknięcie

- Miejsce: Postacie z aktywnym filtrem tomu, sprawdzone w motywie Gryffindor przy 1280×880 i 1600×900.
- Specyfikacja: `spec/03-postacie.md`, „Zachowanie strony”: „krzyżyk na rogu. Cała książka jest przyciskiem »Zamknij tom«”.
- Jest: przycisk zajmuje tylko prostokąt książki (204×84). Krzyżyk 26×26 wystaje 7 px nad nią i 9 px w prawo. Kliknięcie w wystającą część nic nie robi (element pod kursorem to `span.close` poza przyciskiem). Klikalne jest około 17×19 px z 26×26.
- Powtórzenie: strona główna, wybierz tom 7, przejdź do „Postacie”, kliknij prawą górną część czerwonego krzyżyka (przy 1280 px punkt 547, 104). Filtr zostaje. Kliknięcie w środek krzyżyka (540, 112) zamyka tom.
- Zrzut: `raporty/zrzuty/km-visual-qa-03-r0/blad-krzyzyk.png`
- Plik: `views/characters.py` (CSS `.st-key-ch_close_volume`, `.close`)

### 2. drobny: słowo „Tom” na książce ma 12 px

- Miejsce: Postacie z filtrem tomu, każda szerokość i motyw.
- Specyfikacja: `spec/zasady.md` §5: „opis najmniejszy 12,5 px. Nic mniejszego”.
- Jest: `font-size` 12 px (z `.st-key-ch_volume .page`).
- Powtórzenie: wybierz tom na stronie głównej, przejdź do „Postacie”, odczytaj styl `.st-key-ch_volume .page span`.
- Zrzut: `raporty/zrzuty/km-visual-qa-03-r0/stan-tom1-1280x880.png`
- Plik: `views/characters.py`

### 3. drobny: przy 1279 px książka tomu jest ściśnięta

- Miejsce: Postacie z filtrem tomu, okno 1279 px (poniżej bazowej szerokości).
- Specyfikacja: `spec/03-postacie.md`, „Zachowanie strony”: książka 204×84 px.
- Jest: 195×84 px. Przy 1000 i od 1280 px ma 204×84.
- Powtórzenie: ustaw okno 1279×900, wybierz tom 7, przejdź do „Postacie”, zmierz `.st-key-ch_volume`.
- Zrzut: `raporty/zrzuty/km-visual-qa-03-r0/stan-tom7-1279.png`
- Plik: `views/characters.py` (element flex bez `flex-shrink: 0`, to przypuszczenie)

### Obserwacje poza zakresem strony (niezaliczone jako błędy)

- Drugi przystanek klawisza Tab to przewijany kontener `stMain`, bez widocznego obrysu. Dotyczy wspólnej powłoki aplikacji, nie strony Postacie.
- Przy 700 px menu w nagłówku jest obcięte na „Tiara Przydziału” (`waskie-700.png`). Plików nagłówka i przewijania menu nie sprawdzałem.

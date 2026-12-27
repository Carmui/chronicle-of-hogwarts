# km-visual-qa, zadanie 04 (Spells & Potions), runda r1

## Status

`gotowe z uwagami`: jeden błąd ważny (wykres użyć Expecto Patronum przy 880 px wysokości) i jeden drobny, niepoprawiony od r0 (obrys fokusu fiolek). Sprawdzony stan: HEAD 2585309.

- **Zrzuty:** `raporty/zrzuty/km-visual-qa-04-r1/`. 4 motywy przy 1280 i 1600 px (`spells-<dom>-<szerokość>.png`), świeże i obejrzane, `scrollWidth` równy szerokości okna. Arkusze wszystkich 85 ruchów różdżki: `arkusz-ruch-1.png` do `-5.png`.
- **Testy:** `test_spells.py` i testy fundamentu: 277 passed, 1 failed. Nie przeszedł `tests/test_app.py::test_header_has_two_rows_below_900[600]` (przekroczony czas oczekiwania). Po ponownym uruchomieniu 6 z 6 przypadków tego testu przeszło, więc uznaję to za chwilowe przeciążenie.
- **Konsola serwera:** bez błędów i ostrzeżeń.
- **Konsola przeglądarki:** tylko 404 na `/spells/_stcore/health` i `/spells/_stcore/host-config` (wewnętrzne adresy Streamlita przy wejściu na podstronę). Żadnych zapytań do zewnętrznych adresów. Linku do Tableau nie otwierałem.
- Swój proces Streamlita zamknąłem, port 8513 jest wolny.

### Uwagi z poprzednich raportów

| Uwaga | Wynik |
|---|---|
| km-visual-qa-04-r0 nr 1: „Filozoficzny” wystaje z książki tomu | naprawione: wszystkie 7 tytułów mieści się w kartce (najdłuższy 93 px na 93,8 px), przy 1280, 1366, 1535, 1536, 1600 i 1920 |
| km-visual-qa-04-r0 nr 2: naczynie w księdze mniejsze niż w szafce | naprawione: przy 1280×880 naczynie w księdze ma 108–149 px, na półce 94 px |
| km-visual-qa-04-r0 nr 3: obrys fokusu fiolek -2 px | **nadal występuje** (otwarty problem nr 2) |
| km-ux-critic nr 2: szuflada liczy eliksiry z tomu, strona pokazuje wszystkie | naprawione: naczynia spoza tomu mają krycie 0,3 i opis „Does not appear in the chosen book”, otwarte ma 1; liczba w szufladzie zgadza się dla tomów 1–7 |
| km-ux-critic nr 5: opis nie reaguje na filtr tomu | naprawione: „Spells from the chosen book” |
| km-ux-critic nr 8: tomy I–VII na wykresie | naprawione: oś ma cyfry 1–7 |

### Kryteria odbioru (`spec/04`)

| Kryterium | Wynik |
|---|---|
| Spis, przewracanie i filtry dają spójny stan | spełnione: 6 pigułek z każdym z 7 tomów i bez tomu (48 kombinacji), puste wyniki, „Clear filters”, pełne okrążenie w Offensive (17) i All (85), wszystkie 85 pozycji z pozycją „N of M” |
| Najdłuższa nazwa i opis mieszczą się bez ucinania (1280) | spełnione: wszystkie 85 zaklęć i 6 eliksirów, przy 1280×880 nic nie wystaje poza kartkę i nic na siebie nie nachodzi |
| Zaklęcie z samymi zerami nie psuje wykresu | spełnione: test przechodzi; w danych takiego zaklęcia nie ma, więc `chart_html([0]*7)` wstawiłem do księgi w przeglądarce (`zera-1280x880.png`) |
| Postać z „Who casts it” otwiera kartę | spełnione: Slughorn (mysz), Amos (Enter), Draco (spacja); powrót zachowuje zaklęcie |
| Fiolka otwiera eliksir, spis wraca do zaklęcia | spełnione |
| Brak poziomego przewijania przy 1280 | spełnione; także 1279, 1100, 900, 899 i 390 px |
| Bez przewijania w pionie: 1280×880, 1600×900, 1920×911 | spełnione: domyślnie, z każdym filtrem tomu, z najdłuższym opisem, z każdym eliksirem; dodatkowo 1366, 1535 i 1536×880 |
| Układ zgodny z makietą przy 1280 i 1920 | spełnione, z uwagą w „Odstępstwach” |

### Sprawdzone nowe elementy i zasady wspólne

- Pigułki: 6 w jednym rzędzie obok książki tomu przy 1280, 1366, 1535, 1536, 1600 i 1920, bez nachodzenia na tytuł, opis i książkę.
- Źródło pod wykresem: adres `https://public.tableau.com/app/profile/skybjohnson/viz/TheSpellsofHarryPotter/HarryPotterSpells`, `target="_blank"`, `rel="noopener"`.
- `finite-incantatem` pokazuje „No data” zamiast wykresu i znika ze spisu przy wybranym tomie. 10 zaklęć z pustą listą pokazuje „No data” w „Who casts it”.
- Ruch różdżki (85 rysunków, 1280×880 i 1536×880): żaden nie wychodzi poza pole 380×150, podpis „start” nie leży na linii, gwiazdce ani tekście. Najmniejsze pole ma 303×120 px (1536) i 344×136 px (1280).
- Klawiatura: Tab przez pigułki, spis, przełączniki, link źródła, rzucających i fiolki; strzałki, Enter i spacja w spisie; fokus zostaje na „Next spell” po przewróceniu; krzyżyk tomu działa Enterem.
- Wyszukiwarka przy włączonej kategorii Offensive otwiera Waddiwasi, Protego Horribilis i Veritaserum.
- Motywy: tytuły, oprawa, wykres, ruch różdżki i obrys fokusu zmieniają kolor. Najmniejszy tekst ma 12,5 px. Przy `prefers-reduced-motion` przejścia mają 0 s.

### Niepewne (nie zgłaszam jako błędy)

- `spec/zasady.md` §10 wymaga tekstowej alternatywy dla grafik z danymi. Rysunek ruchu różdżki ma `aria-hidden` i nie ma opisu (podpis „Illustrative drawing”). Bez zmian od r0.

## Zmienione pliki

Tylko `raporty/km-visual-qa-04-r1.md` i `raporty/zrzuty/km-visual-qa-04-r1/` (zrzuty, skrypty Playwright, logi).

## Odstępstwa od specyfikacji

Zgodne z makietą albo bez wpływu na działanie, bez zmian od r0:

1. Odstęp między księgą a półką przy 1280–1535 px wynosi 14 px, a `spec/04` „Układ” p. 3 mówi 24 px. Makieta ma ten sam układ.
2. Kropki i punkt startowy ruchu różdżki skalują się razem z rysunkiem, więc „4 px co 10 px” i „10 px” nie są stałe w pikselach.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

25 z 85 rekordów `spells.json` ma w `source` wpis „to be verified” (samodzielny albo obok adresu Tableau), oraz wszystkie 6 eliksirów. Prawdziwości danych nie sprawdzałem.

## Otwarte problemy

### 1. ważny: wykres Expecto Patronum jest spłaszczony, łodygi 25, 1, 4 i 6 mają tę samą wysokość

- **Miejsce:** Spells & Potions, każdy motyw, okno 1280×880 i 1366×880 (w mniejszym stopniu 1440×880 i 1535×880). To zaklęcie otwierane domyślnie.
- **Specyfikacja:** `spec/04` „Księga”, „Prawa strona”: „Wysokość proporcjonalna do maksimum w danym zaklęciu”; „Układ” p. 4: od 1280×880 strona mieści się w oknie także dla najdłuższych danych.
- **Jest (zmierzone):** wykres ma 84 px, łodygi dla 25, 1, 4, 6 mają 10,5, 10, 10 i 10 px. Wykres nie pokazuje różnic między tomami. Przy 1280×900 wykres ma 104 px (łodyga 25: 30,5 px), przy 1440 i 1535×880 130 px (56,5 / 10 / 10 / 13,5 px; wartości 1 i 4 nadal wyglądają tak samo). Przy 1600×900 i 1920×911 jest czytelny (202 i 305 px). Przyczyna: 14 rzucających zajmuje 4 rzędy, wykres się kurczy (`flex: 0 1 320px`), a `.stem` ma `min-height: 10px`. Pozostałe zaklęcia mają przy 1280×880 co najmniej 130 px wykresu.
- **Kroki:** otworzyć `/spells` w oknie 1280×880.
- **Zrzuty:** `wykres-expecto-domyslny-1280x880.png`, `wykres-expecto-wycinek-1280x880.png`; dla porównania `spells-gryffindor-1280.png` (1280×1000).
- **Plik:** `km/components/spellbook.py` (`.chart`, `.people`, `.stem`).

### 2. drobny: obrys fokusu fiolek ma odstęp -2 px zamiast 2 px (z r0)

- **Miejsce:** Spells & Potions, każdy motyw, listwa (1280) i szafka (1920).
- **Specyfikacja:** `spec/zasady.md` §10: obrys 2 px „z odstępem 2 px”; wyjątek dotyczy tylko przycisków domów w nagłówku.
- **Jest:** `outline-offset: -2px` na wszystkich 6 naczyniach. Grubość i kolor są poprawne, fokus jest widoczny.
- **Kroki:** otworzyć stronę i naciskać Tab, aż fokus trafi na fiolkę.
- **Zrzuty:** `fokus-vial-1280.png`, `fokus-vial-1920.png`.
- **Plik:** `km/components/potion_shelf.py` (`.shelf button:focus-visible`).

# km-visual-qa, zadanie 04 (Zaklęcia i eliksiry), runda r0

## Status

`gotowe z uwagami`: nie znalazłem błędów blokujących ani ważnych. Są trzy drobne niezgodności (sekcja „Otwarte problemy”). Sprawdzony stan: HEAD 7c0f113.

- **Zrzuty:** `raporty/zrzuty/km-visual-qa-04-r0/`. 4 motywy przy 1280 i 1600 px (`zaklecia-<dom>-<szerokość>.png`), wszystkie świeże i obejrzane, `scrollWidth` równy szerokości okna.
- **Testy:** `test_spells.py` i testy fundamentu (`theme`, `data`, `geo`, `ui`, `app`): 266 passed.
- **Konsola serwera:** bez błędów i ostrzeżeń.
- **Konsola przeglądarki:** tylko 404 na `/zaklecia/_stcore/health` i `/_stcore/host-config`, czyli wewnętrzne adresy Streamlita przy wejściu na podstronę. Innych błędów brak. Żadnych zapytań do zewnętrznych adresów.
- Swój proces Streamlita zamknąłem, port 8604 jest wolny.

### Kryteria odbioru (`spec/04`)

| Kryterium | Wynik |
|---|---|
| Spis, przewracanie i filtry dają spójny stan | spełnione: 4 kategorie, pełne okrążenie w każdej, 7 tomów, pusta lista, „Wyczyść filtry” |
| Najdłuższa nazwa i opis mieszczą się bez ucinania (1280) | spełnione: wszystkie 25 zaklęć i 6 eliksirów, bez treści poza kartką przy 1280×880 i 1920×911 |
| Zaklęcie z samymi zerami nie psuje wykresu | spełnione: test przechodzi; zrzut `zera-1280x880.png` (w danych takiego zaklęcia nie ma, wykres z `chart_html([0]*7)` i „Brak danych” wstawiłem do księgi w przeglądarce) |
| Postać z „Kto je rzuca” otwiera kartę | spełnione: mysz (Luna) i Enter (Hermiona) |
| Fiolka otwiera eliksir, spis wraca do zaklęcia | spełnione |
| Brak poziomego przewijania przy 1280 | spełnione; także 1279, 1100, 900, 899 i 390 px |
| Bez przewijania w pionie: 1280×880, 1600×900, 1920×911 | spełnione: domyślnie, z filtrem tomu, z najdłuższym opisem, z każdym eliksirem; dodatkowo 1535×880 i 1536×880 |
| Układ zgodny z makietą przy 1280 i 1920 | spełnione, z uwagami z sekcji „Odstępstwa” |

### Sprawdzone interakcje i zasady wspólne

- Klawiatura: Tab przez pigułki, spis, księgę i fiolki; strzałki w spisie; Enter i spacja; fokus zostaje na „Następne” po przewróceniu strony; krzyżyk tomu działa Enterem.
- Mysz: fiolka unosi się o 4 px po najechaniu i zostaje uniesiona po otwarciu (`aria-pressed="true"`).
- Eliksir: przełączniki chodzą cyklicznie w kolejności z szafki, filtry go nie zamykają, szafka zawsze ma 6 naczyń.
- Powrót z Postaci i Strony głównej zachowuje otwartą pozycję. Zmiana domu w nagłówku przy otwartym eliksirze też.
- Wyszukiwarka ze Strony głównej otwiera zaklęcie (Accio, Lumos) i eliksir (Felix Felicis).
- Motywy: tytuły, oprawa (np. Ravenclaw `#1B3463`), wykres i ruch różdżki zmieniają kolor. Kolory płynów i drewna są stałe.
- Najmniejszy tekst na stronie ma 12,5 px. Przy `prefers-reduced-motion` przejścia mają 0 s.

### Niepewne (nie zgłaszam jako błędy)

- `spec/zasady.md` §10 wymaga tekstowej alternatywy dla grafik z danymi. Rysunek ruchu różdżki (`wand_path`) ma `aria-hidden` i nie ma opisu. Jest podpisany „Rysunek poglądowy”, więc nie jest jasne, czy liczy się jako grafika z danymi.
- Przy 390 px menu w nagłówku jest przewinięte i widać tylko część pozycji (`waskie-390.png`). Nagłówek nie należy do zadania 04, a specyfikacja nie opisuje go dla tej szerokości.

## Zmienione pliki

Tylko `raporty/km-visual-qa-04-r0.md` i `raporty/zrzuty/km-visual-qa-04-r0/` (zrzuty, skrypty Playwright, logi serwera). `git status` jest czysty.

## Odstępstwa od specyfikacji

Zgodne z makietą albo bez wpływu na działanie, więc nie liczę ich jako błędów:

1. Odstęp między księgą a półką przy 1280–1535 px wynosi 14 px, a `spec/04` „Układ” p. 3 mówi 24 px. Makieta, która rozstrzyga o proporcjach, ma ten sam układ.
2. Kropki i punkt startowy ruchu różdżki skalują się razem z rysunkiem, więc wymiary „4 px co 10 px” i „10 px” nie są stałe w pikselach.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

Wszystkie zaklęcia (25) i eliksiry (6), zgodnie z zapowiedzią właściciela. Braków w danych nie oceniałem.

## Otwarte problemy

### 1. drobny: słowo „Filozoficzny” wystaje z książki filtra tomu

- **Miejsce:** Zaklęcia i eliksiry, każdy motyw, okno od 1280 do 1535 px, filtr tomu 1.
- **Specyfikacja:** `spec/04` „Układ”, „Filtr tomu”: książka jak na Postaciach z tytułem, przy oknie poniżej 1536 px ok. 156 px szerokości.
- **Jest:** nazwa ma 80 px, a strona książki 70 px. Tekst wychodzi 4,9 px poza kartkę i dochodzi do krawędzi oprawy (prawy brzeg tekstu 612,2 px, książki 612 px). Ostatnia litera leży na oprawie. Przy 1536 px i szerzej tytuł się mieści.
- **Kroki:** otworzyć Stronę główną w oknie 1280×880, kliknąć tom 1 na półce, przejść z menu do „Zaklęcia i eliksiry”.
- **Zrzuty:** `ksiazka-tom1-1280.png`, `tom1-gryffindor-1280x880.png`.
- **Plik:** `views/spells.py` (`.st-key-sp_volume .name` i `.page` w `@media (min-width: 1280px)`).

### 2. drobny: naczynie w księdze jest mniejsze niż w szafce

- **Miejsce:** Zaklęcia i eliksiry, każdy motyw, 1280×880, Wywar Żywej Śmierci.
- **Specyfikacja:** `spec/04` „Księga”, „Eliksir w księdze”: „powiększone naczynie tego eliksiru (rysunek ten sam co w szafce), które wypełnia stronę do stopki”.
- **Jest:** rysunek w księdze ma 84 px wysokości, a to samo naczynie na półce 94 px. Miejsce zabierają nazwa w dwóch wierszach i długi opis wyglądu. Pozostałe eliksiry mają w tym oknie 125–149 px. Przy 1280×1000 Wywar ma 204 px.
- **Kroki:** otworzyć stronę w oknie 1280×880 i kliknąć na półce „Wywar Żywej Śmierci”.
- **Zrzut:** `eliksir-wywar-zywej-smierci-1280x880.png`.
- **Plik:** `km/components/spellbook.py` (`.left > .bottle`).

### 3. drobny: obrys fokusu fiolek ma odstęp -2 px zamiast 2 px

- **Miejsce:** Zaklęcia i eliksiry, każdy motyw, listwa (1280) i szafka (1920).
- **Specyfikacja:** `spec/zasady.md` §10: obrys 2 px w kolorze `t` (na ciemnym tle `on_dark`) „z odstępem 2 px”. Wyjątek opisano tylko dla przycisków domów w nagłówku.
- **Jest:** `outline-offset: -2px`, obrys biegnie wewnątrz przycisku. Grubość i kolor są poprawne, fokus jest dobrze widoczny.
- **Kroki:** otworzyć stronę i naciskać Tab, aż fokus trafi na fiolkę.
- **Zrzuty:** `fokus-fiolka-1280.png`, `fokus-fiolka-1920.png`.
- **Plik:** `km/components/potion_shelf.py` (`.shelf button:focus-visible`).

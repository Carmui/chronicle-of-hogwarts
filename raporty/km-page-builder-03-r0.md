# km-page-builder, zadanie 03, runda r0

## Status

`gotowe z uwagami`: strona działa, a jej testy i testy fundamentu przechodzą. Uwagi: test Tiary `test_theme_changes_only_on_the_result` stał się niestały i wymaga poprawki w cudzym pliku, jest kilka odstępstw, a wszystkie dane czekają na weryfikację.

- **Testy fundamentu i strony:** 313 passed (203 fundamentu, 110 w `tests/test_characters.py`).
- **Pełny `pytest`:** 347 passed, 1 failed (`tests/test_quiz.py::test_theme_changes_only_on_the_result`, przyczyna w „Prośbach”).
- **Konsola:** serwer na porcie 8512 bez błędów i ostrzeżeń. W przeglądarce są tylko odpowiedzi 404 na wewnętrzne adresy Streamlita `/_stcore/`, które pomijają też testy Tiary. Proces zamknięty.
- **Zrzuty:** `raporty/zrzuty/km-page-builder-03-r0/`, 4 motywy × 1280 i 1600 px, `scrollWidth` równy szerokości okna. Dodatkowe stany: `ponad12`, `12`, `1`, `najechanie`, `pusta-lista`, `szarosc`, `fokus`, `dom-null`, `waskie` (700 px). Widok domyślny obejrzałem w 4 motywach przy obu szerokościach, stany dodatkowe co najmniej w jednej szerokości.

### Kryteria odbioru

- [x] Lista, sieć i karta pokazują tę samą osobę (przeglądarka; AppTest dla każdej postaci sprawdza sieć i kartę).
- [x] Hermiona → Harry → Draco samym klikaniem w sieć (`test_walk_through_the_network`).
- [x] Osoba z 1 relacją (Lockhart) i z 12 (Ron) wyglądają poprawnie (zrzuty).
- [x] Harry ma 28 relacji: widać 12 i napis „Ukryto 16 słabszych relacji”.
- [x] Ta sama osoba daje identyczne współrzędne (`test_layout_is_deterministic_and_starts_at_the_top`).
- [x] Typ relacji jest czytelny w odcieniach szarości (zrzut `szarosc`).
- [x] Etykiety nie przecinają linii, kół ani innych etykiet. Test liczy to dla wszystkich postaci oraz dla 1–12 etykiet dowolnej długości, we wszystkich trzech rozmiarach pola.
- [x] Każda relacja wskazuje istniejące postacie, a para występuje raz.
- [x] 34 postacie, każda ma co najmniej 1 relację (razem 101 relacji).
- [x] 300 postaci i 600 relacji: przebieg w `AppTest` poniżej 3 s, liczba widżetów stała.

Sprawdzone też: cała sieć klawiaturą, wyszukiwarka, pusta lista, filtr domu po przyjściu z wyniku Tiary, powrót z innej strony, brak wartości na karcie. Filtr tomu ustawia strona główna, która jest jeszcze szkieletem, więc plakietkę sprawdziłem na małym skrypcie testowym z gotowym stanem.

## Zmienione pliki

- `views/characters.py`
- `km/components/relation_graph.py` (nowy)
- `km/components/character_card.py` (nowy)
- `data/characters.json`: 34 rekordy, 11 istniejących `id` bez zmian
- `data/relations.json`: 101 rekordów, 10 istniejących `id` bez zmian
- `tests/test_characters.py` (nowy)

## Odstępstwa od specyfikacji

1. **„uczeń” zamiast „nauczyciel”**, gdy w środku jest nauczyciel, a na obwodzie jego uczeń. Inaczej sieć Snape'a nazywałaby Hermionę nauczycielem. Styl linii i legenda bez zmian.
2. **Nad opisem relacji jest wiersz „imię · dom · typ”**, np. „Draco Malfoy · Slytherin · konflikt”. Kolor koła musi mieć obok nazwę domu (`zasady.md` §4).
3. **Karta przechodzi pod sieć poniżej 1440 px**, a nie dokładnie przy 1280 px. W szerokiej kolumnie portret stoi obok danych.
4. **Sieć ma trzy rozmiary pola** (720, 600 i 480 px). Przeglądarka bierze największe, które się mieści, więc tekst nigdy się nie zmniejsza.
5. **Etykieta w sieci ma najwyżej 116 px**, dłuższa kończy się wielokropkiem. W obecnych danych żadna nie jest ucięta.
6. **Wyszukiwarka działa w trakcie pisania** (`live=True`). Po powrocie z innej strony pole jest puste, a filtr domu i osoba zostają.

## Prośby o zmiany w cudzych plikach

1. `tests/test_quiz.py`, `test_theme_changes_only_on_the_result`: po `page.wait_for_url("**/postacie?dom=slytherin")` dodać `wait_ready(page)`.
   - Objaw: test nie przeszedł w 3 z 6 kolejnych powtórzeń. Na commicie bazowym przeszedł 6 na 6 razy.
   - Przyczyna: test klika menu ok. 40 ms po zmianie adresu, gdy nagłówek jeszcze się przerysowuje, i trafia w sąsiedni link „Postacie”. Pokazał to zapis zdarzeń w przeglądarce. Odkąd strona Postacie ma treść, zdarza się to częściej.
   - Sprawdzenie: ten sam scenariusz z `wait_ready` przeszedł 10 na 10 razy.

## Rekordy „do weryfikacji”

Wszystkie 34 postacie i 101 relacji. Dane wpisałem z wiedzy własnej, bez sprawdzania w źródłach. Na początek warto sprawdzić:

- `volumes`: Cho Chang (brak tomu 6), Syriusz Black (tom 7 przez Kamień Wskrzeszenia), Bellatriks (tom 4 tylko we wspomnieniu), Pettigrew (tomy 1–2 pominięte, bo występuje jako szczur), Lucjusz (brak tomu 6).
- Daty bez roku (McGonagall, Molly, Artur, Umbridge, Slughorn, Lockhart, Trelawney, Flitwick, Sprout) i sam rok (Dumbledore, Tonks, Bellatriks, Lucjusz). Resztę daty pominąłem, bo nie byłem jej pewien.
- Różdżki bez długości (Lucjusz) i bez rdzenia (Hagrid). Ron ma wpisaną drugą różdżkę, używaną od tomu 3.
- Domy spoza głównej treści książek: Umbridge, Lockhart, Trelawney.
- Patronusy Rona, Lupina i Tonks.

## Otwarte problemy

1. Schemat zna tylko przyjaźń, konflikt i nauczyciela, więc rodzina i małżeństwa mają typ „przyjaźń”, a pokrewieństwo wyjaśnia `note`. Osobny typ „rodzina” wymagałby zmiany `dane.md`, `km/data.py` i legendy.
2. Bellatriks i Voldemort mają typ „nauczyciel”, bo uczył ją czarnej magii. To decyzja do potwierdzenia.
3. Linie między osobami z obwodu mają kolor `line` zgodnie ze specyfikacją i na tle strony są bardzo jasne.

# km-reviewer, zadanie strony, runda r1

Zakres: `7c0f113..2585309`, strony 02–06 i zmiany w fundamencie.

## Status

`gotowe z uwagami`: kod działa i jest dobry. Nie ma uwag blokujących ani ważnych, jest 7 drobnych. Wszystkie uwagi z r0 są naprawione.

### Uwagi z r0

| Nr | Uwaga | Stan |
|---|---|---|
| 1 | Testy Strony głównej i Mapy zależne od liczby i doboru rekordów | naprawione; dwa podobne miejsca w innych plikach opisuje uwaga 1 poniżej |
| 2 | Napis „Tom” 12 px | naprawione, 12,5 px w `volume_book` |
| 3 | Nieprawdziwy opis wyniku po zmianie motywu | naprawione, z testem |
| 4 | Pusty zbiór `places` lub `spells` kończył się wyjątkiem | naprawione, `DataError` z testem |
| 5 | Nieużywana `active_filter()` | naprawione, usunięta |
| 6 | Nieaktualne opisy w `km/data.py` i `spec/dane.md` | naprawione |

Sprawy odłożone w r0:
- Usunięte: `route_km` i `haversine_km`, kopie `volume_book`, `_DRAFT_FIELDS`.
- Nadal jest: nadpisywanie stylu kwadratów tomów przez `!important` (`km/components/spellbook.py:176-177`). Działa poprawnie.

### Testy

Wszystkie testy: **747 passed**, 0 failed, 0 pominiętych, tyle samo co w `--collect-only`. Pięć równoległych procesów, nic nie trzeba było powtarzać.

| Grupa | Wynik |
|---|---|
| `test_spells`, część A | 16 passed, 52 s |
| `test_spells`, część B | 51 passed, 107 s |
| `test_characters` | 270 passed, 97 s |
| `test_quiz`, `test_app`, `test_data`, `test_geo`, `test_theme`, `test_ui` | 251 passed, 180 s |
| `test_home`, `test_map` | 159 passed, 164 s |

Próba z rosnącymi danymi: na kopii projektu dodałem 2 postacie, 2 relacje, 2 zaklęcia i miejsce poza trasą. Uruchomiłem testy stron, danych, `test_geo` i `test_ui`, bez `test_start_label_does_not_cover_the_line`.
- 2 testy nie przeszły z powodu własnych założeń (uwaga 1).
- `test_map` wykrył nachodzące etykiety mojego testowego miejsca. To jego zadanie, a nie wada testu.
- `test_home` przeszedł w całości.

### Aplikacja

- Port 8516: konsola serwera bez błędów i ostrzeżeń. Mój proces jest zamknięty.
- Przeglądarka, 5 stron: tylko odpowiedzi 404 na wewnętrzne adresy Streamlita `/_stcore/`, jak w r0. Żadnych żądań poza aplikację.
- Tom wybrany w jednej sesji nie pojawia się w drugiej.
- Wydajność przy 172 postaciach: ponowny przebieg każdej strony w `AppTest` trwa najwyżej 0,05 s, a wybór osoby z listy w przeglądarce 0,24 s. Strona Postacie wysyła do komponentów ok. 40 KB.

### Zakazy

| Sprawdzenie | Wynik |
|---|---|
| `set_option`, `components.v1` | brak |
| Adresy zewnętrzne ładowane przez aplikację | brak; linki do źródeł tylko otwierają nową kartę |
| `requirements*.txt`, `.streamlit/` | bez zmian |
| Odwołania do `DOCS/` w kodzie | brak |
| `data-testid` poza `km/theme.py` | brak |
| Hasła, klucze, adresy e-mail | brak; commity mają adres noreply |

### Punkty wskazane przez orkiestratora

- **Usunięcie `_DRAFT_FIELDS`:** poprawne. Rekord „to be verified” bez wartości jest odrzucany, z testem dla każdego takiego pola.
- **`uses_by_volume`:** 7 liczb albo `[]` działa w walidacji, na wykresie, w filtrze tomu, w liczniku i w wyszukiwarce.
- **Linki z danych:** adres i tekst są zabezpieczone, a link na karcie postaci powstaje tylko dla adresu z `https://harrypotter.fandom.com/`. Problem dotyczy tylko kilku źródeł naraz (uwaga 2).
- **Stan (§7):** bez zmian na gorsze. „See characters from your house” zmienia osobę zgodnie ze specyfikacją.

### Spójność danych

- Odwołania istnieją, każda postać ma co najmniej 2 relacje, `short_name` i nazwy są jednoznaczne, opisy relacji się nie powtarzają.
- Nikt nie rzuca zaklęcia, które nie pada w żadnym z jego tomów.
- Liczby 84 zaklęć zgadzają się z `raporty/zaklecia-tableau-lista.md` poza dwiema opisanymi poprawkami (Expecto Patronum, Legilimens).
- Wyszukiwanie amerykańskiej pisowni i polskich znaków niczego nie znalazło.

## Zmienione pliki

Moje: ten raport i pliki pomocnicze w `raporty/zrzuty/km-reviewer-strony-r1/` (poza gitem). Kopię projektu do próby usunąłem.

Sprawdzone: 66 plików z `git diff` od `7c0f113`. Drzewo robocze jest czyste, nie ma plików spoza gita.
- **02–06:** strony, komponenty, dane i testy z list **Pliki**, w tym zmiana nazw zdjęć na `london.jpg` i `oxford.jpg`.
- **Fundament:** `app.py`, `km/data.py`, `km/geo.py`, `km/theme.py`, `km/ui.py`, `tools/screenshot.py` i ich testy. Zmiany są zgodne z `zasady.md` i `dane.md`, a `spec/01` częściowo za nimi nie nadąża (uwaga 7).
- **Pozostałe:** `spec/`, `CLAUDE.md`, `.claude/agents/`, raporty.

## Odstępstwa od specyfikacji

Uwagi 2 i 7.

## Prośby o zmiany w cudzych plikach

Uwagi 1–7 poniżej, każda z właścicielem pliku.

## Rekordy „do weryfikacji”

| Zbiór | Do weryfikacji |
|---|---|
| `relations` | 598 z 598 (decyzja właściciela) |
| `potions` | 6 z 6 (decyzja właściciela) |
| `spells` | 1 w całości (Finite Incantatem), 24 z adresem Tableau i dopiskiem „to be verified” |
| `volumes`, `characters`, `places`, `houses`, `quiz` | 0 |

## Otwarte problemy

### Uwagi

1. **drobna: dwa testy zależą od doboru rekordów.** Oba nie przeszły w próbie na kopii.
   - `tests/test_spells.py:52`: Finite Incantatem musi być jedynym zaklęciem bez liczb. Test zawodzi po dodaniu drugiego, choć `dane.md` na to pozwala.
   - `tests/test_characters.py:560-562`: „dobb” musi pasować tylko do Zgredka. Test zawodzi po dodaniu np. Emmy Dobbs.
   - Oczekiwana zmiana: w pierwszym sprawdzać tylko sam rekord `finite-incantatem`, w drugim liczyć oczekiwaną listę z danych. Właściciel: 04 i 03.

2. **drobna: podpisy źródeł nie obsługują wszystkiego, na co pozwala pole `source`.** Obecnych danych to nie dotyczy, oba przypadki potwierdziłem uruchomieniem funkcji.
   - `km/components/character_card.py:77`: dwa źródła rozdzielone ` ; ` trafiają w całości do jednego `href`, więc link nie działa.
   - `km/components/spellbook.py:54`: podpis „Skyler Johnson, Tableau” pojawia się przy każdym zaklęciu z liczbami, także gdy `source` wskazuje inne źródło.
   - Oczekiwana zmiana: brać adres z pola `source` rekordu (pierwszy pasujący), a bez niego nie pokazywać podpisu. Właściciel: 03 i 04.

3. **drobna: martwa obsługa pustych pól po usunięciu `_DRAFT_FIELDS`.** Walidacja odrzuca już takie rekordy.
   - `km/components/relation_graph.py:78`, `:323`, `:458`, `:459`: brak `strength` i `note`.
   - `km/components/spellbook.py:58-59`, `:92`: brak `wand_path` i kategorii.
   - `km/components/potion_shelf.py:35`: brak koloru.
   - `views/map.py:134` i zdanie „Pusty tekst znika razem ze swoim H3” w `spec/05-mapa-miejsc.md:44`.
   - Testy stanów, które nie mogą wystąpić: `tests/test_characters.py:161` (cały) i `tests/test_spells.py:99` (część o pustych opisach, kategorii, ruchu różdżki i kolorze).
   - Zostają potrzebne: „No data” dla `uses_by_volume`, `cast_by` i `ingredients`.
   - Oczekiwana zmiana: usunąć te gałęzie i testy. Właściciel: 03, 04, 05, specyfikacja: orkiestrator.

4. **drobna: ta sama reguła „zaklęcie pada w tomie” jest napisana dwa razy.**
   - `views/home.py:114` i `views/spells.py:70`. Obie musiały dostać tę samą poprawkę na pustą listę. Gdy się rozejdą, licznik na szufladzie nie zgodzi się ze spisem.
   - Oczekiwana zmiana: jedna funkcja w `km/ui.py` albo `km/data.py`. Właściciel: 01, użycie: 02 i 04.

5. **drobna: jednoznaczności `short_name` nic nie pilnuje.**
   - `spec/dane.md:46` jej wymaga, ale powtórzone `short_name` przechodzi walidację (sprawdzone) i nie ma na to testu. Dziś dane są poprawne.
   - Oczekiwana zmiana: test w `tests/test_characters.py` albo reguła w `km/data.py`. Właściciel: 03 albo 01.

6. **drobna: `tests/test_map.py:152` sprawdza nieistniejący już napis „Fot.”.**
   - Po tłumaczeniu podpis zaczyna się od „Photo:”, więc ta asercja zawsze przechodzi, nawet gdyby podpis został bez zdjęcia.
   - Oczekiwana zmiana: sprawdzać brak „Photo:”. Właściciel: 05.

7. **drobna: nieaktualne miejsca w dokumentacji.** Właściciel: orkiestrator.
   - `spec/01-fundament.md:35` i `:41`: parametr `dom`, a w kodzie i w `zasady.md` jest `house`.
   - `spec/01-fundament.md:77`: `"opracowanie własne"` zamiast `"own work"` oraz polecenie wypełniania nieznanych pól wartością `null`, sprzeczne z `spec/dane.md:163`.
   - `spec/05-mapa-miejsc.md:48`: „wszystkie `"to be verified"`”, a wszystkie miejsca mają już źródła.
   - `spec/dane.md:17`: nie opisuje zapisu „adres ; to be verified”, którego używają 24 zaklęcia.
   - `.claude/szablon-agenta.md:30`: stara nazwa „Kroniki Hogwartu”.
   - Oczekiwana zmiana: poprawić te miejsca.

### Kryteria odbioru

Mapowanie testów z r0 jest nadal aktualne, nie ma `skip` ani `xfail`. Wymagania z nowych zmian mają testy:

| Zmiana | Test |
|---|---|
| Przygaszone eliksiry spoza tomu | `test_potions_outside_the_volume_are_dimmed_but_open` |
| Źródło na karcie postaci i pod wykresem | `test_card_links_to_the_source_of_the_person`, `test_chart_caption_names_the_source` |
| Osoba z domu po quizie | `test_characters_button_sets_the_filter`, `test_characters_button_keeps_a_person_from_the_house` |
| Stała wysokość pytań | `test_question_height_is_constant_in_narrower_windows` |

Wyglądu i zgodności z makietami nie oceniałem.

### Podejrzenia

brak

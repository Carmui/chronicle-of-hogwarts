# km-reviewer, zadanie 01, runda r0

## Status

`gotowe z uwagami`: fundament działa, testy przechodzą i nie ma uwag blokujących. Są 2 uwagi ważne i 3 drobne. Uwagi 1–3 warto poprawić przed startem stron, bo potem pięciu agentów obejdzie je na własny sposób.

- **Zakres:** od `87cfa91` nie zmienił się żaden śledzony plik, są tylko nowe. Wszystkie należą do sekcji **Pliki** w `spec/01-fundament.md` i są w raporcie budowniczego (poza samym raportem). Plików spoza list nie ma.
- **Pełny `pytest`:** `164 passed in 31.80s`, bez testów pominiętych i niestabilnych.
- **Start aplikacji (port 8522):** 5 stron otwartych, konsola serwera bez błędów i ostrzeżeń. Proces zamknięty.
- **Zakazy:** `set_option`, `components.v1`, `DOCS/`, nowe biblioteki, zmiany w `requirements*.txt`, sekrety, adresy e-mail i selektory poza `km/theme.py`: nie znaleziono. Jedyny adres zewnętrzny jest w `tools/build_geo.py`, uruchamianym ręcznie, co dopuszcza specyfikacja.
- **Kod:** przeczytany w całości. Stan wspólny nie używa kluczy widżetów, motyw jest osobny dla każdej sesji, `st.cache_data` oddaje kopie, a teksty z danych są zabezpieczone przed wstawieniem jako HTML.

### Kryteria odbioru i testy

Każde kryterium ma test z istotną asercją:

| Kryterium | Test |
|---|---|
| Menu i bezpośredni adres | `test_direct_address`, `test_menu_opens_every_page_and_keeps_house` |
| Zmiana domu bez przeładowania | `test_menu_opens_every_page_and_keeps_house` |
| Dwie sesje, różne motywy | `test_two_sessions_have_independent_houses` |
| `?dom=` | `test_house_from_address`, `test_house_from_address_in_browser` |
| Nagłówek 76 px, jeden rząd | `test_header_is_one_row_of_76_px` |
| Uszkodzony JSON | `test_broken_files_give_readable_errors`, `test_bad_value_is_reported_with_file_and_record`, `test_data_error_leaves_header_working` |
| `KM_DATA_DIR`, `data/` nietknięty | `test_loaders_read_from_km_data_dir_and_leave_data_untouched` |
| Kontrast | `test_contrast_is_at_least_wcag_aa` |
| `project()` | `test_project_is_deterministic`, `test_project_keeps_directions`, `test_every_place_fits_in_the_box` |
| `route_km` | `test_route_km_for_the_default_route` |
| 5 stron w `AppTest` | `test_page_runs_without_exceptions` |
| Funkcje tekstu | `test_sort_key_pl_*`, `test_normalize`, `test_plural_pl` |
| `pick_list`, 300 wierszy | `test_pick_list_with_mouse_and_keyboard` |

### Czy interfejs wystarczy stronom 02–06

W większości tak. `km/data.py` i `pick_list` pokrywają potrzeby stron. W próbie w przeglądarce lista po filtrowaniu nie zabierała fokusu z pola wyszukiwania i zachowała wybór. Braki są w `km/ui.py` i `km/theme.py`: uwagi 2, 3 i 4.

### Ocena odstępstwa 1 (puste pola)

**Zasadne na etap zalążków, ale nie jako stan stały.** Bez wyjątku zalążki wymagane przez `01` nie przeszłyby walidacji z `dane.md`. Problemem jest warunek: wyjątek działa dla każdego rekordu `"do weryfikacji"`, a taki status mają dziś wszystkie rekordy w zbiorach objętych wyjątkiem. Specyfikacje 03 i 05 zakładają go też dla części gotowych danych. Brak wartości przejdzie więc walidację także po etapach 03–05 i ujawni się dopiero jako wyjątek na stronie. Do tego w kodzie jest błąd (uwaga 1).

## Zmienione pliki

Tylko ten raport i pliki pomocnicze w `raporty/zrzuty/km-reviewer-01-r0/` (poza gitem).

## Odstępstwa od specyfikacji

brak

## Prośby o zmiany w cudzych plikach

1. `km/data.py`, `km/ui.py`, `km/theme.py` (`km-foundation`): uwagi 1–5.
2. `spec/dane.md` (właściciel projektu lub orkiestrator): opisać wyjątek dla pustych pól i jego koniec. Proponuję: właściciel zbioru uzupełnia te pola w etapach 03–05 i sprawdza to własnym testem, a `_DRAFT_FIELDS` znika przed rundą integracyjną.
3. Popieram trzy prośby budowniczego dotyczące `spec/`. Pomiar przewijania z `spec/zasady.md` §6 rzeczywiście nie widzi przewijania wewnątrz Streamlita.

## Rekordy „do weryfikacji”

Bez zmian względem raportu budowniczego. Do czasu etapu 03 `house: null` u 9 postaci (poza Krumem) oznacza według schematu „spoza czterech domów”, choć dom po prostu nie jest wpisany.

## Otwarte problemy

### 1. `ważna`: walidator przepuszcza puste wartości złego typu

- **Miejsce:** `km/data.py:215` (lista pól: `189–195`), właściciel `km-foundation`.
- **Co jest nie tak:** w rekordzie „do weryfikacji” każde pole z listy przyjmuje i `null`, i `[]`, niezależnie od typu. Potwierdzone: przechodzą `spells.description = []`, `spells.category = []`, `relations.strength = []`, `potions.color = []`, `places.fact = []`, a także `characters.volumes = null` i `spells.uses_by_volume = null`.
- **Kiedy wystąpi:** strona obsłuży `null` w tekście, a dostanie listę, albo wykona `volume in None`. Użytkownik zobaczy wtedy wyjątek zamiast komunikatu `DataError`. Także dopuszczona dziś pusta lista psuje warunek z `04`: `uses_by_volume[volume-1]` daje na zalążkach `IndexError`.
- **Oczekiwana zmiana:** pola listowe przyjmują jako brak tylko `[]`, a pozostałe tylko `null`, z testem obu przypadków.

### 2. `ważna`: `sample_note()` nie pasuje do żadnego z dwóch miejsc użycia

- **Miejsce:** `km/ui.py:116–119` i `COMPONENT_CSS` (`km/ui.py:175`), właściciel `km-foundation`.
- **Co jest nie tak:** funkcja rysuje osobny element Streamlita ze stałym tekstem. Strona główna potrzebuje „Dane przykładowe, pełna fiolka to 500 punktów”, a w `04` podpis stoi pod wykresem wewnątrz komponentu księgi, gdzie `st.html` nie sięga. Klasy `km-sample` nie ma w `COMPONENT_CSS`: w próbnym komponencie tekst miał 15 px zamiast 12,5 px.
- **Kiedy wystąpi:** etapy 02 i 04 napiszą własne wersje podpisu, wbrew `spec/zasady.md` §14 pkt 8.
- **Oczekiwana zmiana:** opcjonalny dalszy ciąg tekstu w `sample_note` i styl `.km-sample` dodany do `COMPONENT_CSS`.

### 3. `drobna`: `filter_pills()` nie da się wyrównać do prawej

- **Miejsce:** `km/ui.py:131–142`, właściciel `km-foundation`.
- **Co jest nie tak:** `03` i `04` chcą pigułek po prawej stronie górnego rzędu. Rząd jest zawsze wyrównany do lewej. W próbie przy 1600 px ostatnia pigułka kończyła się na 1455 px, a margines treści jest na 1560 px. Strona nie może użyć selektora `st-key-km_`, bo zabrania tego test.
- **Oczekiwana zmiana:** parametr wyrównania przekazywany do `st.container(horizontal_alignment=...)`.

### 4. `drobna`: brak publicznej funkcji na ikonę w CSS

- **Miejsce:** `km/theme.py:147` (`_icon_mask`), właściciel `km-foundation`.
- **Co jest nie tak:** `ui.icon()` daje HTML, którego nie da się wstawić do `st.button` ani `st.text_input`. Ikony w takich elementach mają wyszukiwarka w `02` oraz przyciski „w górę”, „w dół” i „usuń” w `05`. Gotowa funkcja jest prywatna.
- **Oczekiwana zmiana:** udostępnić ją pod publiczną nazwą `icon_mask` z krótkim docstringiem.

### 5. `drobna`: `st.stop()` na stronie usuwa stopkę

- **Miejsce:** `app.py:76–82`, właściciel `km-foundation`.
- **Co jest nie tak:** `st.stop()` w pliku strony przerywa też `app.py`, więc nie wykonują się `ui.footer()` ani `ui.sync_aria()`. Potwierdzone na kopii aplikacji: brak wyjątku i brak stopki wymaganej przez `spec/zasady.md` §9.
- **Kiedy wystąpi:** gdy strona zakończy pusty stan przez `st.stop()`. Obecne strony tego nie robią.
- **Oczekiwana zmiana:** rysować stopkę i `sync_aria()` w bloku `finally` albo zapisać w docstringu `km/ui.py`, że strony nie używają `st.stop()`.

### Podejrzenia (niepotwierdzone)

- `spells.wand_path` jest sprawdzane tylko jako niepusty tekst: „to nie jest sciezka” przechodzi walidację. `dane.md` nie wymaga więcej, ale etap 04 wstawi tę wartość do atrybutu `d`. Powinien ją zabezpieczyć i sprawdzić format własnym testem.
- Po „Wstecz” motyw zostaje, a adres może mieć poprzednie `?dom=` (odstępstwo 9 budowniczego). Odświeżenie strony mogłoby wtedy zmienić motyw. Nie sprawdzałem tego.

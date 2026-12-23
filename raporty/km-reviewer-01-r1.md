# km-reviewer, zadanie 01, runda r1

## Status

`gotowe z uwagami`: wszystkie uwagi z r0 są naprawione, testy przechodzą, nie ma uwag blokujących. Są 1 uwaga ważna i 4 drobne.

**Czy pięciu agentów może ruszyć równolegle:** tak, po poprawieniu uwagi 1 i ustaleniu zasady z uwagi 2. Funkcje potrzebne stronom 02–06 są w `km/ui.py`, `km/theme.py`, `km/data.py`, `km/geo.py` i `pick_list`. Uwagi 3–5 nie blokują startu.

- **Zakres:** od `87cfa91` w śledzonych plikach zmieniło się tylko `spec/` (za zgodą właściciela). Wszystkie nowe pliki poza raportami są w sekcji **Pliki** w `spec/01-fundament.md`. Lista zmian r0→r1 pochodzi z raportu budowniczego i zgadza się z datami plików.
- **Pełny `pytest`:** `200 passed in 45.62s`, bez testów pominiętych i niestabilnych.
- **Start aplikacji (port 8522):** 5 stron otwartych, konsola serwera i przeglądarki bez błędów i ostrzeżeń (pominięte są zapytania `_stcore`). Proces zamknięty.
- **Zakazy:** nic nie znaleziono. Jedyny adres zewnętrzny jest w `tools/build_geo.py`, uruchamianym ręcznie, co dopuszcza specyfikacja. `requirements*.txt` bez zmian.

### Uwagi z r0

| Nr | Stan | Podstawa |
|---|---|---|
| 1. Puste wartości złego typu | naprawione | `test_missing_value_is_an_empty_list_only_in_list_fields` (11 pól, oba przypadki) |
| 2. `sample_note()` | naprawione | `test_sample_text`, `test_shared_elements_in_the_browser` |
| 3. Wyrównanie `filter_pills()` | naprawione | `test_shared_elements_in_the_browser` |
| 4. Publiczne `icon_mask()` | naprawione | jw. i `test_icon_urls_are_local` |
| 5. Stopka po `st.stop()` | naprawione | `test_footer_is_drawn_after_st_stop` i własna próba w przeglądarce |
| Podejrzenie: „Wstecz” i `?dom=` | naprawione | `test_address_follows_the_house_after_going_back` i własna próba: Wstecz, Dalej, odświeżenie |
| Podejrzenie: `wand_path` bez kontroli formatu | nadal występuje | do sprawdzenia w etapie 04, `dane.md` nie wymaga więcej |

### Kryteria odbioru i testy

Tabela kryteriów i testów z r0 jest nadal aktualna: każde kryterium ma test z istotną asercją. Nowe testy r1 sprawdzają działanie w przeglądarce, a nie kopię logiki. Nie wykrywają tylko problemów z uwag 1, 3 i 4.

### `sync_aria()`

| Sprawdzenie | Wynik |
|---|---|
| Zmiana strony | nie dodaje nasłuchów, motyw i adres zostają; fokus w menu ginie (uwaga 3) |
| Zmiana motywu | zostawia stare nasłuchy (uwaga 1) |
| Dwie sesje | niezależne |
| Brak elementów (usunięty aktywny link i odnośnik do treści) | bez błędów |
| „Wstecz”, „Dalej”, odświeżenie | motyw i adres zgodne |
| Trzy domy kliknięte naraz | motyw i adres zgodne |
| Menu kliknięte tuż po zmianie domu | adres może zostać ze starym domem (uwaga 4) |

## Zmienione pliki

Tylko ten raport i pliki pomocnicze w `raporty/zrzuty/km-reviewer-01-r1/` (poza gitem).

## Odstępstwa od specyfikacji

brak

## Prośby o zmiany w cudzych plikach

1. `km/ui.py`, `km/theme.py` (`km-foundation`): uwagi 1, 3, 4 i 5.
2. `spec/zasady.md` §12 pkt 2 (orkiestrator, za zgodą właściciela): uwaga 2.

## Rekordy „do weryfikacji”

Bez zmian względem raportu budowniczego.

## Otwarte problemy

### 1. `ważna`: `sync_aria()` nie usuwa starych nasłuchów po zmianie motywu

- **Miejsce:** `km/ui.py:310–327`, właściciel `km-foundation`.
- **Co jest nie tak:** gdy zmieniają się dane komponentu, Streamlit wywołuje jego funkcję ponownie, ale nie uruchamia zwróconego sprzątania. Każda zmiana motywu dokłada więc obserwatora całej aplikacji i 4 nasłuchy, a poprzednie działają dalej ze starym domem.
- **Potwierdzone:** po 12 zmianach motywu i 9 zmianach strony działa 13 obserwatorów zamiast 1. Po 20 zmianach motywu jedna zmiana klasy w aplikacji uruchamia 84 przeszukania strony zamiast 4, a jedno „Wstecz” poprawia adres 21 razy, po kolei na dawne domy.
- **Kiedy wystąpi:** w każdej sesji, w której użytkownik zmienia motyw. Końcowy adres jest dziś poprawny tylko dlatego, że najnowszy nasłuch działa ostatni. Koszt będzie rósł razem z treścią stron.
- **Oczekiwana zmiana:** na początku funkcji posprzątać po poprzednim wywołaniu (funkcja sprzątająca zapamiętana w zmiennej modułu JS) i dodać test, że po kilku zmianach motywu działa jeden komplet nasłuchów.

### 2. `drobna`: cudze dane w trakcie pracy psują testy fundamentu

- **Miejsce:** `spec/zasady.md` §12 pkt 2; `tests/test_app.py` i `views/home.py:6–8`. Właściciel zasady: orkiestrator.
- **Co jest nie tak:** każdy agent ma mieć zielony `test_app.py`, a ten test otwiera wszystkie strony na prawdziwym `data/`. Strona główna czyta postacie, zaklęcia, eliksiry i miejsca.
- **Potwierdzone:** z uszkodzonym `characters.json` w kopii danych nie przechodzi 11 z 52 testów `test_app.py`.
- **Kiedy wystąpi:** gdy agent 03, 04 lub 05 ma akurat niedokończony plik, pozostali zobaczą błędy, których nie spowodowali. Mogą zgłosić `przerwane` albo próbować naprawiać cudze pliki.
- **Oczekiwana zmiana:** dopisać w §12, że błąd `test_app.py` wskazujący na cudzą stronę lub cudzy plik danych agent uruchamia ponownie, a jeśli się powtarza, opisuje w raporcie i nie przerywa pracy.

### 3. `drobna`: wybór strony klawiaturą gubi fokus w menu

- **Miejsce:** `km/ui.py:273–284` i `app.py:44`, właściciel `km-foundation`.
- **Co jest nie tak:** aktywna strona dostaje inny klucz kontenera (`km_nav_active`), więc link powstaje od nowa. `keepFocus()` obsługuje tylko przyciski domów i pigułki.
- **Potwierdzone:** po fokusie na „Postacie” i Enter fokus ma `BODY`. Następny Tab trafia na „Zaklęcia i eliksiry”, więc miejsce w kolejności się nie gubi, ale obrys znika.
- **Oczekiwana zmiana:** po zmianie strony oddawać fokus aktywnemu linkowi menu, z testem.

### 4. `drobna`: adres ze starym domem po szybkim kliknięciu menu

- **Miejsce:** `km/ui.py:303–312`, właściciel `km-foundation`.
- **Co jest nie tak:** `syncAddress()` działa tylko przy zmianie domu i po „Wstecz”. Link menu kliknięty, zanim nagłówek się odświeży, wpisuje do adresu poprzedni dom i nikt tego nie poprawia.
- **Potwierdzone:** kliknięcie „Slytherin”, a po 0 lub 20 ms „Postacie”, daje motyw Slytherin i adres `/postacie?dom=gryffindor`. Od 60 ms jest dobrze. To pomiar lokalny. Okno zależy od czasu odpowiedzi serwera, więc na hostingu może być dłuższe (tego nie sprawdzałem).
- **Kiedy wystąpi:** po odświeżeniu takiej strony wróci poprzedni motyw.
- **Oczekiwana zmiana:** sprawdzać adres także po zmianie strony, np. przekazując do komponentu bieżącą stronę w `data`.

### 5. `drobna`: `set_house()` wywołane w treści strony nie odświeża nagłówka

- **Miejsce:** `km/theme.py:111–116` (docstring), właściciel `km-foundation`.
- **Co jest nie tak:** nagłówek i style powstają przed treścią strony. Próba na kopii: strona quizu z `set_house('slytherin')` w treści ma adres `?dom=slytherin`, ale nagłówek i przełącznik zostają w Gryffindorze do następnego przebiegu.
- **Kiedy wystąpi:** w etapie 06, który ma zmieniać motyw od razu na ekranie wyniku.
- **Oczekiwana zmiana:** dopisać w docstringu, że funkcję wywołuje się w callbacku, a w treści strony trzeba po niej wywołać `st.rerun()`.

### Podejrzenia (niepotwierdzone)

brak nowych

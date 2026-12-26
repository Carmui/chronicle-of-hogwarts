# Zasady projektu „Chronicle of Hogwarts”

Ten plik czyta każdy agent przed każdym zadaniem. Jest nadrzędny wobec specyfikacji stron: gdy coś się kłóci, wygrywa ten plik, a konflikt opisz w raporcie.

## 1. Produkt

Fanowski dashboard o świecie Harry'ego Pottera. Nazwa aplikacji to „Chronicle of Hogwarts” (zawsze w tej formie). Cały interfejs, adresy stron i dane są wyłącznie po angielsku (pisownia brytyjska, nazwy jak w brytyjskim wydaniu książek). Specyfikacje, raporty i komentarze w kodzie zostają po polsku. Estetyka: biblioteka czarodzieja (książki, pergamin, fiolki, koperta). Zasada nadrzędna: **każda ozdoba albo pokazuje dane, albo jest klikalna i dokądś prowadzi**. Czysta dekoracja jest dozwolona tylko jako tło dla takich elementów.

**Teksty w specyfikacjach:** polskie napisy cytowane w `spec/01`–`06` opisują znaczenie tekstu. Obowiązująca angielska wersja jest w kodzie i w `data/`. Nowy napis piszemy od razu po angielsku.

Pięć stron:

| Strona | Plik | `url_path` | Specyfikacja |
|---|---|---|---|
| Home | `views/home.py` | (domyślna) | `02-strona-glowna.md` |
| Characters | `views/characters.py` | `characters` | `03-postacie.md` |
| Spells & Potions | `views/spells.py` | `spells` | `04-zaklecia-i-eliksiry.md` |
| Map of Places | `views/map.py` | `map` | `05-mapa-miejsc.md` |
| Sorting Hat | `views/quiz.py` | `sorting-hat` | `06-tiara-przydzialu.md` |

## 2. Technologia

- Python 3.11+ (środowisko lokalne: 3.15 w `.venv`).
- Zależności są przypięte w `requirements.txt` (streamlit 1.69.0, pandas, plotly) i `requirements-dev.txt` (pytest, playwright). **Nowej biblioteki nie dodajesz.** Jeśli uważasz, że jest potrzebna, opisz to w raporcie i przerwij zadanie.
- Elementy, których Streamlit nie ma, budujemy przez `st.components.v2.component(name, html=, css=, js=)`. Nie używamy `components.v1`, osobnego frontendu (React, Vite) ani zewnętrznych CDN.
- Wykresy statystyczne (np. radar w quizie) mogą korzystać z Plotly. Ilustracje z danymi (półka, fiolki, mapa, sieć) to SVG w komponentach v2.
- Fonty i ikony są serwowane lokalnie z `static/` (`server.enableStaticServing = true`). Nic nie jest ładowane z internetu w czasie działania aplikacji.

## 3. Struktura i własność plików

```
app.py                       konfiguracja strony, stan domyślny, motyw, nagłówek, nawigacja
km/theme.py                  HOUSES, tokeny, get_house(), set_house(), inject_css(), selektory data-testid
km/data.py                   wczytywanie, walidacja, st.cache_data, DataError
km/ui.py                     elementy wspólne stron i pomocnicze funkcje tekstu (lista w 01)
km/geo.py                    odwzorowanie mapy (bez importu Streamlita)
km/quiz_logic.py             logika quizu (bez importu Streamlita)
km/components/<nazwa>.py     jeden komponent v2 na plik
views/*.py                   strony
data/*.json                  dane (schematy w dane.md)
data/geo/uk_ie.json          obrys lądu
static/fonts/  static/icons/ fonty i ikony SVG
tests/                       test_<obszar>.py
tools/                       skrypty deweloperskie (zrzuty, budowa geo)
raporty/                     raporty agentów; raporty/zrzuty/ jest poza gitem
```

Każda specyfikacja ma sekcję **Pliki**. Agent zmienia tylko pliki ze swojej listy. Gdy potrzebuje zmiany w cudzym pliku, **nie edytuje go**, tylko opisuje w raporcie dokładną potrzebę (plik, funkcja, powód). Wyjątek: dopisanie własnego pliku testów w `tests/`.

## 4. Motywy domów

### Tokeny

| Klucz | Nazwa | `d` ciemny | `dd` najciemniejszy | `t` główny | `c` kolor danych | Ikona |
|---|---|---|---|---|---|---|
| `gryffindor` | Gryffindor | `#651519` | `#3E0B0F` | `#A3262A` | `#A3262A` | lew |
| `slytherin` | Slytherin | `#14493A` | `#0A2B22` | `#1F7A55` | `#1F7A55` | wąż |
| `ravenclaw` | Ravenclaw | `#1B3463` | `#0E1D3B` | `#2F5FA8` | `#2F5FA8` | orzeł |
| `hufflepuff` | Hufflepuff | `#3D3224` | `#221B12` | `#8F6000` | `#C98A0A` | borsuk |

Kolory wspólne (niezależne od motywu):

| Token | Wartość | Użycie |
|---|---|---|
| `bg` | `#F8F2E4` | tło strony |
| `card` | `#FFFDF7` | karty, pola |
| `line` | `#E8DEC6` | obramowania, separatory |
| `ink` | `#2B2622` | tekst główny |
| `ink2` | `#5F564E` | tekst drugorzędny |
| `on_dark` | `#F6EFDD` | tekst na `d` i `dd` |
| `a` | `#FFFFFF` | akcent (księżyc, kreska aktywnej strony, obwódki, ozdoby), jednakowy w każdym motywie, tylko na `d`, `dd` i `t`; na jasnym tle zamiast niego `t` |
| `wood` | `#A9814F` → `#8A6438` | półki (gradient) |
| `neutral` | `#7A6F66` | osoba lub element spoza czterech domów |

### Reguły

1. Motyw zmienia **tylko** elementy interfejsu: nagłówek, tytuły, przyciski, panele, ozdoby (tokeny `d`, `dd`, `t`).
2. Kolor `c` należy do domu, nie do motywu. Fiolka Gryffindoru jest czerwona w każdym motywie. Kolor danych zawsze występuje razem z nazwą domu w tekście.
3. Tekstu nie stawiamy na `#C98A0A` ani na `a`. Te kolory idą w kształty, a tekst obok ma kolor `ink`. Jedyny wyjątek: inicjały i pierwsze litery w kołach postaci w kolorze `c`. Ich kolor to token `on_c` domu: `#FFFFFF` dla Gryffindoru, Slytherinu i Ravenclawu, `ink` dla Hufflepuffu. Na `neutral` są białe.
4. Aktywny dom żyje w `st.session_state["house"]`. **Zakaz `st.config.set_option` do zmiany wyglądu**, bo działa globalnie dla wszystkich sesji.
5. `inject_css()` ustawia na `:root` zmienne `--km-d`, `--km-dd`, `--km-t` oraz stałe `--km-a`, `--km-bg`, `--km-card`, `--km-line`, `--km-ink`, `--km-ink2`, `--km-on-dark`. Komponenty v2 używają tych zmiennych, a nie wpisanych na sztywno kolorów motywu.
6. Selektory `data-testid` (wnętrze Streamlita) i `.st-key-km_*` (nagłówek i elementy wspólne) są zdefiniowane jako stałe w `km/theme.py`, nigdzie indziej. Własne układy strona styluje w swoim pliku `views/*.py`, tylko przez `.st-key-<prefiks>*` z prefiksem strony: `ho_` (Strona główna), `ch_` (Postacie), `sp_` (Zaklęcia), `ma_` (Mapa), `qu_` (Tiara). Ten sam prefiks mają klucze widżetów strony (§7).

### Kontrast (sprawdzany testem)

Każda para tekst/tło musi mieć kontrast co najmniej 4,5:1 (WCAG). Test `tests/test_theme.py` liczy go dla par: `ink`/`bg`, `ink`/`card`, `ink2`/`bg`, `ink2`/`card`, `on_dark`/`d` i `on_dark`/`dd` każdego domu, `t`/`bg` każdego domu (tytuły), `#FFFFFF`/`t` każdego domu (przyciski główne), `on_c`/`c` każdego domu i `#FFFFFF`/`neutral` (inicjały w kołach postaci).

Wyjątek: tytuł strony Mapa miejsc leży na pergaminie i zachowuje kolor domu. Jako duży tekst potrzebuje kontrastu 3:1, a najniższy zmierzony to 3,57:1.

## 5. Typografia i kształt

- Tytuły: **Gelasio 700**. Treść: **Inter 400/500/600**. Pliki w `static/fonts/` z polskimi znakami, z dołączonymi licencjami OFL.
- Rozmiary: H1 44 px, H2 22–27 px, treść 15–16 px, opis najmniejszy 12,5 px. Nic mniejszego.
- Promienie: karty 16–20 px, przyciski 10 px, plakietki filtrów 999 px (pigułka).
- Ikony: własne liniowe SVG w `static/icons/`, `viewBox="0 0 24 24"`, `stroke-width="1.8"`, `fill="none"`, `stroke="currentColor"`. Ikony domów i `moon` mogą mieć też pełne kształty (`fill="currentColor"`), bo sama linia jest w małym rozmiarze nieczytelna. Minimalny zestaw: `moon`, `lion`, `snake`, `eagle`, `badger`, `search`, `book`, `door`, `link`, `close`, `arrow-up`, `arrow-down`, `download`, `heart`, `home`.

## 6. Układ i rozmiary

- Projekt bazowy: okno 1600×1000. Nagłówek 76 px. Poziome marginesy treści 40 px.
- Od 1280 px w górę: brak poziomego przewijania (mierzone funkcją `scroll_width(page)` z `tools/screenshot.py`; `document.documentElement.scrollWidth` w Streamlicie niczego nie wykrywa, bo treść przewija się w wewnętrznym elemencie).
- Poniżej 900 px kolumny układają się jedna pod drugą.
- Aplikacja jest dashboardem: od 1280 px szerokości i 880 px wysokości okna strona mieści się bez przewijania w pionie, także z aktywnymi filtrami i dla najdłuższych danych. Przewijać się może tylko długa lista wewnątrz swojego pola. W mniejszym oknie przewijanie strony jest dozwolone.

## 7. Stan wspólny

Klucze w `st.session_state`. Domyślne wartości ustawia `app.py` przy każdym uruchomieniu skryptu, jeśli klucza brak.

| Klucz | Typ | Domyślnie | Znaczenie | Kto zapisuje |
|---|---|---|---|---|
| `house` | `str` | `"gryffindor"` | aktywny motyw | nagłówek, wynik quizu |
| `volume` | `int` 1–7 lub `None` | `None` | filtr tomu w całej aplikacji | półka, plakietka „Filtr” |
| `character_id` | `str` | `"hermione-granger"` | wybrana postać | Postacie, wyszukiwarka, Zaklęcia, Tiara |
| `character_house_filter` | `str` lub `None` | `None` | filtr domu na liście postaci | Postacie, wynik quizu |
| `spell_id` | `str` | `"expecto-patronum"` | wybrane zaklęcie | Zaklęcia, wyszukiwarka |
| `place_id` | `str` lub `None` | `None` | wybrane miejsce na mapie | Mapa, mini mapa |
| `quiz` | `dict` | `{"answers": {}, "step": 0, "done": False}` | stan quizu | Tiara |

- Żaden z tych kluczy nie jest kluczem widżetu. Streamlit kasuje stan widżetu po zmianie strony, więc widżety mają własne klucze z prefiksem strony (np. `ch_search`), a wartość przepisujemy do kluczy wspólnych w callbacku.
- Parametr `?house=<klucz>` ustawia motyw przy wejściu. Błędna wartość daje `gryffindor` bez komunikatu o błędzie.
- `st.page_link` i `st.switch_page` gubią parametry adresu, więc zawsze przekazuj `query_params={"house": st.session_state.house}`.

## 8. Dane

- Wszystko, co widać na ekranie, pochodzi z `data/*.json`. Liczby w tekstach liczymy z danych, nie wpisujemy ich na sztywno.
- Schematy, minimalne liczności i reguły walidacji są w `dane.md`.
- **Nie wymyślamy faktów.** Rekord ma pole `source`: konkretne źródło, dokładnie `"to be verified"` albo, dla treści wymyślonych w projekcie, `"own work"` (`dane.md`). Liczby ilustracyjne (punkty domów, użycia zaklęć) mają w zbiorze `is_sample: true`, a interfejs pokazuje pod wykresem „Sample data”.
- Opisy piszemy własnymi słowami.

## 9. Prawa autorskie

- Nie używamy herbów, logotypów, kadrów, zdjęć ani wizerunków aktorów, filmowych krojów pisma ani cytatów z książek.
- Wyjątek od zakazu zdjęć: zdjęcia prawdziwych miejsc na Mapie miejsc, z Wikimedia Commons, na licencji CC0, CC BY, CC BY-SA albo z domeny publicznej. Leżą w `static/places/`, a pod każdym jest podpis z autorem, licencją i linkami.
- Wszystkie pozostałe grafiki rysujemy od zera w SVG. Portrety postaci zastępują inicjały.

## 10. Dostępność

- Każdy klikalny element w komponencie to `<button>` (albo `<a>` przy nawigacji) z `aria-label`, obsługą klawiatury i widocznym fokusem: obrys 2 px w kolorze `t` z odstępem 2 px. Na ciemnym tle (`d`, `dd`) obrys ma kolor `on_dark`. Wyjątek: okrągłe przyciski domów w nagłówku mają odstęp 5 px, żeby obrys nie zlewał się z obwódką aktywnego domu.
- Elementy graficzne z danymi mają tekstową alternatywę (`aria-label` albo ukryta tabela lub lista).
- Informacja nie może być przekazana wyłącznie kolorem: zawsze jest też tekst, kształt albo styl linii.
- Przy `prefers-reduced-motion: reduce` wszystkie animacje i przejścia są wyłączone.

## 11. Testy

- `pytest` z katalogu głównego. Logika i walidacja: zwykłe testy. Strony: `streamlit.testing.v1.AppTest` (strona uruchamia się bez wyjątków, kluczowe stany).
- Każdy agent pisze testy we własnym pliku `tests/test_<obszar>.py`. Wspólne fixtures w `tests/conftest.py` należą do `01`.
- Zrzuty ekranu robi `tools/screenshot.py` (Playwright): strona × dom × szerokość (1280, 1600) → `raporty/zrzuty/<agent>-<zadanie>-<runda>/<strona>-<dom>-<szerokość>.png` (opcja `--out`). Każdy agent i każda runda mają własny folder, nazwany jak raport. Cudzych zrzutów nie nadpisujesz ani nie używasz jako własnych, chyba że orkiestrator wskaże je w poleceniu.

## 12. Definicja ukończenia (każde zadanie)

1. `streamlit run app.py` startuje bez błędów i ostrzeżeń w konsoli.
2. Przechodzą testy agenta i testy fundamentu (`tests/test_theme.py`, `test_data.py`, `test_geo.py`, `test_ui.py`, `test_app.py`). Testy innych stron mogą w trakcie pracy równoległej chwilowo nie przechodzić; pełny `pytest` jest warunkiem rundy integracyjnej, którą prowadzi orkiestrator. Gdy test fundamentu nie przechodzi z powodu cudzego pliku lub cudzej strony, agent uruchamia go ponownie po chwili. Jeśli błąd się powtarza, opisuje go w raporcie i pracuje dalej. Cudzych plików nie poprawia i nie zgłasza z tego powodu statusu `przerwane`.
3. Strona jest obejrzana na zrzutach w 4 motywach przy 1280 i 1600 px.
4. Interakcje ze specyfikacji są sprawdzone w przeglądarce (Playwright), nie tylko w kodzie.
5. Wszystkie kryteria odbioru ze specyfikacji są odhaczone albo opisane jako niespełnione.
6. Raport `raporty/<agent>-<zadanie>-<runda>.md` (runda: `r0` pierwsze podejście, `r1`, `r2` poprawki) zawiera: zmienione pliki, odstępstwa od specyfikacji, prośby o zmiany w cudzych plikach, rekordy `"to be verified"` i otwarte problemy.

## 13. Agenci sprawdzający (obowiązki orkiestratora)

1. Agent sprawdzający startuje dopiero, gdy wszyscy budowniczy zakończyli pracę. Kilku sprawdzających może pracować równolegle. W tym czasie nikt nie zmienia kodu ani danych.
2. Przed uruchomieniem sprawdzających orkiestrator zapisuje listę i sumy kontrolne wszystkich plików projektu poza `raporty/` i plikami ignorowanymi przez git, a po ich pracy ją porównuje. Samo `git diff` nie wystarcza, bo praca budowniczych nie jest jeszcze zacommitowana.
3. Każda różnica unieważnia sprawdzenie: orkiestrator pokazuje ją właścicielowi i nie cofa jej sam.
4. Punkty 1–3 dotyczą też `km-data-curator`. Jego propozycje orkiestrator pokazuje właścicielowi z numerami i linkami do źródeł. Do `data/*.json` wprowadza tylko pozycje zaakceptowane po numerach, sprawdza, czy pole „było” zgadza się z plikiem, i uruchamia testy. Brak odpowiedzi to brak zgody.

## 14. Wygląd i teksty bez szablonowości

Stosują ją budowniczy, a `km-ux-critic` według niej ocenia. Gdy specyfikacja strony wprost opisuje element, wygrywa specyfikacja.

1. **Tekst mówi coś konkretnego.** Bez powitań, haseł i zdań, które pasowałyby do każdej strony („Odkryj magiczny świat”, „Wszystko w jednym miejscu”). Test: jeśli po usunięciu zdania użytkownik niczego nie traci, zdania nie ma.
2. **Opisy nie są z jednej formy.** Opisy postaci, zaklęć i miejsc nie zaczynają się tak samo i nie powtarzają tego, co widać obok (nazwy, domu, kategorii).
3. **Nie ma elementów spoza specyfikacji.** Bez dodatkowych przycisków, filtrów, plakietek, liczników i podpowiedzi. Każda kontrolka coś zmienia, a zmiana jest widoczna.
4. **Nie widać domyślnego Streamlita.** Przyciski, pola i komunikaty mają styl projektu. Gotowe klocki (`st.metric`, `st.info`, `st.expander`, `st.tabs`) nie zastępują elementów ze specyfikacji. Wyjątek: `st.error` przy błędzie danych.
5. **Ikony tylko z `static/icons/`.** Bez emoji w interfejsie i w tekstach.
6. **Strona ma jeden główny element** (półka, sieć, księga, mapa, pytanie) i to on pierwszy przyciąga wzrok. Reszta jest spokojniejsza. Bez kart w kartach.
7. **Efekty tylko ze specyfikacji.** Bez dodatkowych gradientów, cieni, poświat i animacji.
8. **To samo wygląda i nazywa się tak samo na każdej stronie:** pigułki filtrów, wybrany wiersz, przyciski, puste stany, odstępy, nazwy działań. Elementy wspólne bierzesz z `km/ui.py` i `km/components/pick_list.py`, nie piszesz własnych wersji.

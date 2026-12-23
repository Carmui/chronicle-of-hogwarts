# 01. Fundament

Wykonywany jako pierwszy i samodzielnie. Pozostałe etapy (02–06) tylko wypełniają strony i nie powinny ruszać tych plików.

## Pliki

`app.py`, `km/__init__.py`, `km/theme.py`, `km/data.py`, `km/ui.py`, `km/geo.py`, `km/components/__init__.py`, `km/components/pick_list.py`, `views/*.py` (puste szkielety), `data/*.json` (zalążki), `data/geo/uk_ie.json`, `.streamlit/config.toml`, `static/icons/*.svg`, `tests/conftest.py`, `tests/test_theme.py`, `tests/test_data.py`, `tests/test_geo.py`, `tests/test_app.py`, `tests/test_ui.py`, `tools/screenshot.py`, `tools/build_geo.py`.

Fonty w `static/fonts/` są dostarczone wcześniej. Nie podmieniaj ich.

## Cel

Działająca aplikacja z pięcioma pustymi stronami, wspólnym nagłówkiem, przełączaniem motywów per sesja, warstwą danych z walidacją i odwzorowaniem mapy. Strony mają tylko H1 i jedno zdanie opisu z ich specyfikacji.

## Nagłówek

Pasek na całą szerokość okna, wysokość **76 px**, tło `dd`, bez cienia. Elementy w jednym rzędzie, wyśrodkowane w pionie, poziome marginesy 40 px:

1. **Logo:** ikona `moon` 26 px w kolorze `a`, obok „Chronicle of Hogwarts” (Gelasio 700, 24 px, `on_dark`, bez zawijania). Kliknięcie prowadzi na stronę główną.
2. **Menu:** 5 linków (Inter 500, 15 px, `on_dark` z przezroczystością 80%; aktywny 100%), odstęp 34 px. Aktywny link ma pod tekstem kreskę **3 px** w kolorze `a` o szerokości tekstu linku, 14 px nad dolną krawędzią paska, a poniżej 900 px 4 px nad dolną krawędzią linku (na samej krawędzi biel zlewa się z tłem strony).
3. **Przełącznik motywu** (wyrównany do prawej): tekst „Motyw: **<Nazwa domu>**” (15 px, `on_dark`), potem 4 okrągłe przyciski **38 px** z tłem `c` danego domu i ikoną 26 px w kolorze `on_c` tego domu (`zasady.md` §4), odstęp 8 px. Przycisk aktywnego domu ma obwódkę 2 px w kolorze `a` z odstępem 2 px. Każdy przycisk ma `aria-label="Motyw: <Nazwa domu>"` i `aria-pressed`.

Przy 1280 px cały nagłówek mieści się w jednym rzędzie bez zawijania. Poniżej 1440 px: nazwa w logo ma 20 px, odstęp między linkami menu 22 px, a tekst „Motyw: …” jest ukryty wizualnie (zostaje dla czytników ekranu). Poniżej 900 px menu i przełącznik motywu przechodzą do drugiego rzędu.

Tytuł karty przeglądarki (`st.set_page_config(page_title=...)`): „<Nazwa strony> · Chronicle of Hogwarts”.

## Wzorzec techniczny

```python
pages = [st.Page("views/home.py", title="Strona główna", default=True), ...]
nav = st.navigation(pages, position="hidden")

with st.container(key="km_header", horizontal=True, vertical_alignment="center"):
    for p in pages:
        st.page_link(p, query_params={"dom": st.session_state.house})
    for h in HOUSES:
        st.button(HOUSES[h].name, key=f"km_house_{h}", on_click=set_house, args=(h,))
nav.run()
```

- `set_house(h)` ustawia `st.session_state.house` i `st.query_params["dom"]`. Nieznany klucz domu jest ignorowany.
- Odczyt `?dom=` przy wejściu odbywa się w `app.py`, przed narysowaniem nagłówka.
- Styl nagłówka idzie przez `.st-key-km_header`. Wbudowany pasek Streamlita (`stHeader`) i jego marginesy (`stMainBlockContainer`) ukrywamy i zdejmujemy selektorami ze stałych w `km/theme.py`.
- Ikony w przyciskach wstawiamy przez CSS `mask-image` z `static/icons/`. Tekst przycisku (nazwa domu) jest ukryty wizualnie, ale dostępny dla czytników ekranu.

## Motyw

- `km/theme.py`: `HOUSES` (dataclass z tokenami z `zasady.md` §4), `COMMON` (kolory wspólne), `get_house() -> House`, `set_house(key)`, `inject_css()`, `contrast_ratio(fg, bg) -> float`.
- `inject_css()` wywoływane raz na przebieg skryptu w `app.py`. Ustawia zmienne CSS na `:root`, fonty, tło `bg`, kolor `ink`, nagłówki Gelasio, styl przycisków (główny: tło `t`, tekst biały, promień 10 px) i plakietek filtrów.
- `.streamlit/config.toml`: `base = "light"`, `backgroundColor = "#F8F2E4"`, `textColor = "#2B2622"`, fonty przez `[[theme.fontFaces]]`: `app/static/fonts/Gelasio-Variable.ttf` (`weight = "400 700"`) i `app/static/fonts/Inter-Variable.ttf` (`weight = "400 600"`), `font = "Inter, sans-serif"`, `headingFont = "Gelasio, serif"`, `server.enableStaticServing = true`, `client.toolbarMode = "minimal"`.

## Elementy wspólne: `km/ui.py` i `km/components/pick_list.py`

Strony 02–06 powstają równolegle, więc wszystko, czego używa więcej niż jedna strona, powstaje tutaj. Każda funkcja ma krótki opis użycia w docstringu.

`km/ui.py`:
- `page_header(title, subtitle)`, `footer()`, `sample_note(meta)` („Dane przykładowe” tylko przy `is_sample: true`), `icon(name, size, color)`;
- `filter_pills(...)`: pigułki filtrów z opcjonalną kropką koloru (Postacie, Zaklęcia, Mapa), wygląd według `03`;
- `active_filter(...)`: plakietka aktywnego filtra z przyciskiem zdjęcia (Strona główna, Postacie, Zaklęcia);
- `empty_state(text, button)`: pusty stan z opcjonalnym przyciskiem;
- `volume_squares(volumes)`: 7 kwadratów „Występuje w tomach” według `03` (Postacie, Zaklęcia);
- `COMPONENT_CSS`: wspólne style do wstawiania w komponentach v2 (przycisk, wiersz listy, widoczny fokus, `prefers-reduced-motion`).

Czyste funkcje bez Streamlita, w tym samym pliku:
- `sort_key_pl(text)`: sortowanie z polskimi literami („Ł” po „L”);
- `normalize(text)`: porównywanie bez wielkości liter i polskich znaków („łódź” = „lodz”);
- `plural_pl(n, one, few, many)`: odmiana, np. 1 przystanek, 3 przystanki, 12 przystanków.

`km/components/pick_list.py` (komponent v2): przewijana lista wyboru dla Postaci i Zaklęć. Dostaje wiersze (`id`, `title`, `subtitle`, opcjonalnie inicjały i kolory koła), `selected` i wysokość, a zwraca `id` wybranego wiersza. Cała lista to **jeden** element Streamlita niezależnie od liczby wierszy. Wiersze to przyciski, strzałki góra/dół przenoszą fokus, wybrany wiersz jest przewijany do widoku. Teksty z danych wstawia jako tekst, nie jako HTML.

## Dane

- `km/data.py` według `dane.md`: funkcje `load_*`, czyste walidatory, `DataError`.
- Katalog danych jest konfigurowalny: zmienna środowiskowa `KM_DATA_DIR`, domyślnie `data/`. Strony wołają `load_*()` bez argumentów, więc ta sama strona działa na danych prawdziwych i testowych.
- `tests/conftest.py` daje fixture `data_dir`: kopiuje `data/` do katalogu tymczasowego, ustawia na niego `KM_DATA_DIR`, czyści `st.cache_data` przed testem i po nim, i zwraca ścieżkę. Test może podmienić w kopii dowolny plik (np. wygenerować 300 postaci) bez dotykania `data/`.
- Zalążki plików JSON: `volumes` (7) i `houses` (4) w komplecie; `characters` z postaciami potrzebnymi do relacji Hermiony z `03`; `relations` z jej 10 relacjami; `spells` z 8 zaklęciami z `04`; `potions` z 6 eliksirami z `04`; `places` z 10 miejscami z `05`; `quiz` z 7 pytaniami z kompletną strukturą, przy czym 6 z nich ma tekst zastępczy „Pytanie do napisania (N)”. Pola, których nie znasz, wypełnij `null` albo pustą listą, a `source` ustaw na `"do weryfikacji"` (w `quiz` i `houses` na `"opracowanie własne"`).

## Mapa: `km/geo.py` i `tools/build_geo.py`

- `tools/build_geo.py` (uruchamiany ręcznie, nie przez aplikację): pobiera Natural Earth 1:10m Admin 0 Countries w formacie GeoJSON, wybiera Wielką Brytanię, Irlandię i Wyspę Man, przycina do prostokąta z `dane.md`, upraszcza (Douglas-Peucker, tolerancja 0,6 px po rzutowaniu) i zapisuje `data/geo/uk_ie.json`. Tylko biblioteka standardowa.
- `km/geo.py`, bez Streamlita:
  - `project(lat, lon) -> (x, y)`: Mercator, `y_m = ln(tan(π/4 + φ/2))`, prostokąt z `dane.md` wpisany w pole 470×520 z zachowaniem proporcji i wyśrodkowany.
  - `haversine_km(a, b) -> float`, promień Ziemi 6371 km.
  - `route_km(points) -> (list[int], int)`: odcinki zaokrąglone do pełnych km, suma to suma zaokrąglonych odcinków.

## Szkielety stron

Każdy plik `views/*.py` wywołuje `km.ui.page_header(title, subtitle)` i nic więcej. Stopkę rysuje `app.py` po `nav.run()`.

## `tools/screenshot.py`

`python tools/screenshot.py --page <url_path|home> --house <klucz|all> --width <1280|1600|all> [--url <adres>] [--out <folder>]` uruchamia aplikację na wolnym porcie (albo używa `--url`), czeka na koniec renderowania i zapisuje pełne zrzuty strony jako `<strona>-<dom>-<szerokość>.png` w folderze `--out` (domyślnie `raporty/zrzuty/`, brakujący folder tworzy). Gdy któryś zrzut się nie uda, kończy się kodem różnym od 0 i wypisuje, którego brakuje. Wypisuje też `scrollWidth` i ostrzeżenie, gdy jest większe od szerokości okna. Wymaga `playwright install chromium`.

## Kryteria odbioru

- [ ] Pięć stron otwiera się z menu i z bezpośredniego adresu (`/postacie`, `/zaklecia`, `/mapa`, `/tiara`).
- [ ] Kliknięcie domu przemalowuje nagłówek i treść bez przeładowania strony; wybór zostaje po przejściu na inną stronę.
- [ ] Dwie karty przeglądarki mogą jednocześnie mieć różne motywy (test Playwright z dwoma kontekstami).
- [ ] `?dom=ravenclaw` otwiera motyw Ravenclaw; `?dom=xyz` daje Gryffindor bez komunikatu o błędzie.
- [ ] Nagłówek ma 76 px wysokości i mieści się w jednym rzędzie przy 1280 px.
- [ ] Uszkodzony JSON (test z plikiem tymczasowym) daje komunikat z nazwą pliku i id rekordu.
- [ ] Test z fixture `data_dir` i podmienionym plikiem pokazuje, że `load_*` czyta z `KM_DATA_DIR`, a `data/` zostaje nietknięty.
- [ ] Testy kontrastu z `zasady.md` §4 przechodzą.
- [ ] `project()` jest deterministyczne; wszystkie 10 miejsc z `05` mieści się w polu 470×520; Glenfinnan ma mniejsze `y` niż Londyn i mniejsze `x` niż Alnwick.
- [ ] `route_km` dla trasy domyślnej z `05` daje `[82, 70, 51, 245, 101, 69, 72, 282]` i 972.
- [ ] `AppTest` uruchamia każdą z 5 stron bez wyjątków.
- [ ] `tests/test_ui.py` sprawdza `sort_key_pl`, `normalize` i `plural_pl` (także 12–14 i 22–24).
- [ ] `pick_list` z 300 wierszami: wybór myszą i klawiaturą działa, a wybrany wiersz jest widoczny (test Playwright na małej aplikacji testowej w katalogu tymczasowym).

## Poza zakresem

Treść stron, komponenty graficzne, logowanie, baza danych.

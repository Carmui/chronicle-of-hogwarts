# 05. Mapa miejsc

Wymaga ukończonego `01` (`km/geo.py` i `data/geo/uk_ie.json` już są).

## Pliki

`views/map.py`, `km/components/parchment_map.py`, `data/places.json`, `tests/test_map.py`.

## Cel

Oglądasz prawdziwe plany filmowe w Wielkiej Brytanii i Irlandii i układasz z nich własną trasę, którą możesz pobrać.

## Układ (1600 px)

- **Lewa część, ok. 1080 px, od nagłówka do dołu okna:** mapa w stylu pergaminu. Woda: gradient `#E3D3AC` → `#EFE3C6`. Ląd `#FBF5E3`, linia brzegowa 1,2 px `#A58E5C`. Mapa wypełnia wysokość i jest wyśrodkowana w poziomie.
  - Na mapie, w lewym górnym rogu: H1 „Mapa miejsc”, opis „Plany filmowe i trasa, którą możesz przejechać”, przełącznik-pigułki „Plany filmowe” / „Świat książek”.
  - W lewym dolnym rogu: „Część filmu” i pigułki „Wszystkie”, „1”…„6”, „7.1”, „7.2”.
- **Prawa część, 520 px:** ciemna karta wybranego miejsca, pod nią „Twoja trasa”, na dole przycisk „Pobierz trasę”.

Przy 1280 px prawa część ma 420 px. Poniżej 900 px przechodzi pod mapę.

## Mapa (komponent v2, SVG)

- Obrys z `load_geo()`, punkty przez `km.geo.project()`. Python liczy współrzędne, JS tylko rysuje.
- Miejsce **na trasie**: koło 26 px w kolorze `dd` z numerem przystanku (biały, 600, 14 px).
- Miejsce **poza trasą**: puste koło 26 px, obrys 2,5 px `dd`, tło `card`.
- Miejsce **wybrane**: dodatkowo poświata (koło 56 px w kolorze `a`, przezroczystość 45%) pod punktem.
- Trasa: kreskowana linia 3 px w kolorze `t` (wzór `10 8`) łącząca przystanki w kolejności.
- Etykiety: Inter 600, 16 px, `ink`, z jasną obwódką tekstu (`paint-order: stroke`, 4 px, kolor lądu), po stronie `label_side`, przesunięte o `label_dy`.
- Filtr części filmu przygasza do 30% miejsca, których `films` nie zawiera wybranej części. Trasa się nie zmienia.
- Kliknięcie punktu albo etykiety ustawia `place_id`. Punkty to `<button aria-label="<name>, <role>">`.

## Karta miejsca

- Tło gradient `d` → `dd`, promień 20 px, padding 28 px.
- Nazwa (Gelasio 700, 27 px, `on_dark`), `fact` (16 px, `on_dark`).
- Przycisk jasny (tło `card`, tekst `ink`): „Dodaj do trasy” albo „Usuń z trasy”.
- Bez wybranego miejsca: „Kliknij miejsce na mapie, żeby zobaczyć szczegóły”.

## Trasa

- H2 „Twoja trasa”, pod nim „N przystanków, X km w linii prostej” (zawsze z „w linii prostej”; poprawna odmiana: 1 przystanek, 2–4 przystanki, 5+ przystanków).
- Lista: pionowa kreskowana linia w kolorze `t` z kółkami 18 px, nazwa (600), po prawej „start” dla pierwszego i „+N km” dla kolejnych.
- Przy każdym wierszu przyciski ikon „w górę” / „w dół” (`aria-label="Przesuń <name> w górę"`) i „usuń”. Pierwszy nie ma „w górę”, ostatni nie ma „w dół”.
- Odległości z `km.geo.route_km()`.
- Pusta trasa: „Kliknij miejsce na mapie, żeby zacząć trasę”.
- „Pobierz trasę” (`st.download_button`, przycisk główny w kolorze `dd`): plik `trasa.csv`, **UTF-8 z BOM**, separator `;`, nagłówki `nr;nazwa;szerokosc;dlugosc;km_od_poprzedniego`, pierwszy wiersz ma pustą odległość. Gdy trasa jest pusta, przycisk jest nieaktywny.

## „Świat książek”

W pierwszej wersji zamiast punktów nad mapą pojawia się karta: „Mapa świata książek jest w przygotowaniu.” Nie wymyślamy położenia miejsc fikcyjnych.

## Dane

`places.json`, wszystkie `"do weryfikacji"`:

| id | Nazwa | lat | lon | role | route_order |
|---|---|---|---|---|---|
| `londyn` | Londyn | 51.5320 | -0.1240 | dworzec King's Cross | 1 |
| `oksford` | Oksford | 51.7500 | -1.2560 | wielkie schody | 2 |
| `lacock` | Lacock | 51.4147 | -2.1170 | sale lekcyjne | 3 |
| `gloucester` | Gloucester | 51.8675 | -2.2466 | szkolne korytarze | 4 |
| `malham-cove` | Malham Cove | 54.0730 | -2.1580 | wapienny klif | 5 |
| `goathland` | Goathland | 54.4008 | -0.7120 | stacja w wiosce | 6 |
| `durham` | Durham | 54.7734 | -1.5762 | krużganki szkoły | 7 |
| `alnwick` | Alnwick | 55.4156 | -1.7060 | lekcje latania | 8 |
| `glenfinnan` | Glenfinnan | 56.8762 | -5.4316 | wiadukt kolejowy | 9 |
| `freshwater-west` | Freshwater West | 51.6600 | -5.0600 | plaża i domek | `null` |

Pole `films` uzupełniaj tylko ze źródeł (z linkiem w `source`). Bez źródła zostaw pustą listę: takie miejsce nie jest przygaszane przy filtrze „Wszystkie”, a przy innym filtrze tak.

## Kryteria odbioru

- [ ] Trasa domyślna ma 9 przystanków i 972 km w linii prostej (odcinki 82, 70, 51, 245, 101, 69, 72, 282) – test.
- [ ] Usunięcie przystanku przelicza numery, linię na mapie i sumę.
- [ ] Zmiana kolejności działa i przelicza odległości.
- [ ] Trasa przetrwa przejście na inną stronę i powrót.
- [ ] `place_id` ustawione na stronie głównej otwiera kartę tego miejsca.
- [ ] Etykiety nie nachodzą na siebie przy 1280 i 1600 px (test geometryczny prostokątów etykiet przy szacunkowej szerokości tekstu + zrzuty).
- [ ] CSV otwiera się poprawnie z polskimi znakami (test: pierwsze 3 bajty to BOM, dekodowanie UTF-8, separator `;`).

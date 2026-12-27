# 05. Mapa miejsc

Wymaga ukończonego `01` (`km/geo.py` i `data/geo/uk_ie.json` już są).

## Pliki

`views/map.py`, `km/components/parchment_map.py`, `data/places.json`, `static/places/`, `tests/test_map.py`.

## Cel

Oglądasz prawdziwe plany filmowe w Wielkiej Brytanii i Irlandii połączone trasą zwiedzania. Po kliknięciu miejsca widzisz jego zdjęcie i czytasz, co tu kręcono i czym to miejsce jest naprawdę.

## Układ

Układ zaakceptował właściciel na makiecie (lokalnie, poza gitem), wariant A: `raporty/zrzuty/propozycja-05/` (`A-slady-1920.png`, `A-slady-1280.png`, `A-poza-trasa-1920.png`). Prawą część zastąpił potem panel ze zdjęciem: `raporty/zrzuty/propozycja-05-opis/` (`opis-1920.png`, `opis-1280.png`). Makiety rozstrzygają o wyglądzie i proporcjach, ich teksty to wypełniacz.

- **Lewa część, od nagłówka do dołu okna i do lewej krawędzi:** mapa w stylu pergaminu. Woda: gradient `#E3D3AC` → `#EFE3C6`, przy prawej krawędzi lekki cień wewnętrzny. Ląd `#FBF5E3`, linia brzegowa 1,2 px `#A58E5C`. Mapa wypełnia wysokość. Od 1536 px stoi mniej więcej pośrodku, poniżej jest dosunięta do prawej, żeby tytuł i filtr nie zasłaniały lądu.
  - Na mapie, w lewym górnym rogu, w tym samym miejscu co na innych stronach: H1 „Mapa miejsc” w jednym wierszu, opis „Plany filmowe i trasa, która je łączy”.
  - W lewym dolnym rogu: „Część filmu” i pigułki „Wszystkie”, „1”…„6”, „7.1”, „7.2”. Pigułki powstają z danych: część, której nie ma w `films` żadnego miejsca, nie ma pigułki, a gdy wszystkie `films` są puste, całego filtra (z podpisem) nie ma.
- **Prawa część, 520 px, poniżej 1536 px 420 px:** ciemny panel wybranego miejsca od nagłówka do dołu okna i do prawej krawędzi, gradient `d` → `dd`, jak panel mini mapy na Stronie głównej.
- Od 1280×880 px strona mieści się w oknie bez przewijania (`zasady.md` §6), z każdym miejscem.
- Poniżej 900 px prawa część przechodzi pod mapę.

Filtr tomu (`volume`) nie dotyczy tej strony: miejsca mają części filmu, nie tomy.

## Mapa (komponent v2, SVG)

- Obrys z `load_geo()`, punkty przez `km.geo.project()`. Python liczy współrzędne, JS tylko rysuje.
- Miejsce: koło 26 px w kolorze `dd` z numerem przystanku (biały, 600, 14 px). Miejsce bez `route_order` nie ma numeru ani śladów: puste koło, obrys 2,5 px `dd`, tło `card`.
- Miejsce **wybrane**: dodatkowo poświata (koło 56 px w kolorze `t`, przezroczystość 25%) pod punktem.
- Trasa jest stała: miejsca w kolejności `route_order`. Rysują ją ślady stóp w kolorze `t`, skierowane w stronę następnego. Ślad to dwie elipsy (podeszwa i pięta, razem ok. 11 px), na przemian po lewej i prawej stronie linii (ok. 4 px od niej), co ok. 15 px. Nie wchodzą na koła punktów. Między bliskimi punktami jest co najmniej jeden ślad. Bez animacji.
- Trasa ma tekstową alternatywę: kolejność przystanków w `aria-label` albo ukrytym tekście.
- Etykiety: Inter 600, 16 px, `ink`, z jasną obwódką tekstu (`paint-order: stroke`, 4 px, kolor lądu), po stronie `label_side`, przesunięte o `label_dy`. Przy wybranym miejscu etykieta odsuwa się za poświatę.
- Filtr części filmu przygasza do 30% miejsca, których `films` nie zawiera wybranej części. Trasa się nie zmienia.
- Kliknięcie punktu albo etykiety ustawia `place_id`. Punkty to `<button aria-label="<name>, <role>">`.

## Panel miejsca

- Zdjęcie jak odbitka: ramka 9 px w kolorze `card`, promień 4 px, lekki cień, kadr 3:2 (poniżej 1536 px 16:10), `alt` z `photo_alt`.
- Pod zdjęciem podpis 12,5 px: „Photo: <autor>, Wikimedia Commons, <licencja>”. Autor jest linkiem do strony pliku, a licencja do jej treści; linki otwierają się w nowej karcie.
- `role` (500, 15 px), nazwa (H2, Gelasio 700, 30 px).
- H3 „W filmie” i `in_film`, H3 „Na miejscu” i `on_site` (H3 19 px, tekst 16 px). Wszystko w kolorze `on_dark`.
- Bez wybranego miejsca (`place_id` puste albo nieznane) otwarty jest pierwszy przystanek trasy.
- Miejsce bez zdjęcia zaczyna się od `role`, bez pustej ramki.

## Dane

`places.json` (źródła każdego miejsca są w polu `source`):

| id | Nazwa | lat | lon | role | route_order |
|---|---|---|---|---|---|
| `london` | London | 51.5320 | -0.1240 | dworzec King's Cross | 1 |
| `oxford` | Oxford | 51.7500 | -1.2560 | wielkie schody | 2 |
| `lacock` | Lacock | 51.4147 | -2.1170 | sale lekcyjne | 3 |
| `gloucester` | Gloucester | 51.8675 | -2.2466 | szkolne korytarze | 4 |
| `malham-cove` | Malham Cove | 54.0730 | -2.1580 | wapienny klif | 5 |
| `goathland` | Goathland | 54.4008 | -0.7120 | stacja w wiosce | 6 |
| `durham` | Durham | 54.7734 | -1.5762 | krużganki szkoły | 7 |
| `alnwick` | Alnwick | 55.4156 | -1.7060 | lekcje latania | 8 |
| `glenfinnan` | Glenfinnan | 56.8762 | -5.4316 | wiadukt kolejowy | 9 |

Dla każdego miejsca:
- `in_film`: co się tu działo w filmach, z tytułami części, 1–3 zdania, ≤ 220 znaków.
- `on_site`: czym to miejsce jest naprawdę i co warto na miejscu zobaczyć, 2–3 zdania, ≤ 240 znaków. Nie powtarza `role` ani `in_film`.
- Zdjęcie prawdziwego miejsca z Wikimedia Commons, najlepiej tej części, którą widać w filmie, poziome, bez ludzi na pierwszym planie. Licencja: CC0, domena publiczna, CC BY albo CC BY-SA. Plik `static/places/<id>.jpg`, szerokość 960 px, do 300 KB.

`label_side` i `label_dy` dobierz do dużej mapy; punktem wyjścia jest makieta. Z tych pól korzysta też mini mapa na Stronie głównej (sama omija kolizje), więc testy `tests/test_home.py` muszą nadal przechodzić.

Właściciel zatwierdza teksty i zdjęcia, zanim trafią do `data/` i `static/`.

Pole `films` uzupełniaj tylko ze źródeł (z linkiem w `source`). Liczą się wszystkie plany w danym mieście albo wsi, nie tylko ten z `role` (np. mosty w Londynie), a `in_film` mówi, co tam kręcono. Plany w okolicy (np. Blenheim pod Oksfordem) się nie liczą. Bez źródła zostaw pustą listę: takie miejsce nie jest przygaszane przy filtrze „Wszystkie”, a przy innym filtrze tak.

## Kryteria odbioru

- [ ] Numery i ślady idą w kolejności `route_order` (test).
- [ ] Każde miejsce ma zdjęcie, podpis z autorem i licencją oraz oba teksty (test).
- [ ] Strona nie pobiera niczego z internetu, także zdjęć (test).
- [ ] `place_id` ustawione na stronie głównej otwiera panel tego miejsca.
- [ ] Przy 1280×880, 1600×900 i 1920×911 strona nie przewija się w pionie ani w poziomie: z każdym miejscem (test).
- [ ] Filtr części filmu działa na danych testowych i znika, gdy wszystkie `films` są puste (test).
- [ ] Układ zgadza się z makietą przy 1280 i 1920 px.
- [ ] Etykiety nie nachodzą na siebie ani na punkty przy 1280, 1600 i 1920 px (test geometryczny prostokątów etykiet przy szacunkowej szerokości tekstu + zrzuty).

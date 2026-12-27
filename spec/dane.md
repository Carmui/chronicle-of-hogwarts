# Dane: schematy i walidacja

## Wspólny format pliku

Każdy plik `data/<zbiór>.json` ma ten sam kształt:

```json
{
  "meta": { "dataset": "characters", "is_sample": false, "updated": "2026-12-22" },
  "items": [ { "id": "...", "...": "...", "source": "to be verified" } ]
}
```

- `id` to slug: małe litery ASCII, cyfry i myślniki (`^[a-z0-9]+(-[a-z0-9]+)*$`), unikalny w zbiorze. Wyjątek: `volumes`, gdzie `id` to liczba 1–7.
- `id` nadany raz się nie zmienia, bo odwołują się do niego inne zbiory i stan sesji. Zmiana `id` to jedna zmiana obejmująca wszystkie odwołania (np. `relations`, `spells.cast_by`), z opisem w raporcie.
- Zbiory mogą rosnąć bez zmian w kodzie. Minimalne liczności to dolna granica, nie docelowy rozmiar.
- `source` jest w każdym rekordzie: URL, nazwa publikacji albo dokładnie `"to be verified"`. Kilka źródeł rozdziela ` ; `. Treści wymyślone w projekcie (pytania quizu, punkty domów) mają dokładnie `"own work"`; tej wartości nie używa się dla faktów.
- Klucze domów: `gryffindor`, `slytherin`, `ravenclaw`, `hufflepuff`.
- Tomy: liczby całkowite 1–7.

## Zbiory

### `volumes.json` (właściciel: 02)
| Pole | Typ | Uwagi |
|---|---|---|
| `id` | int 1–7 | numer tomu |
| `title` | str | pełny tytuł wydania brytyjskiego, np. „Harry Potter and the Goblet of Fire” |
| `short_title` | str | „Goblet of Fire”, używany na grzbiecie |
| `chapters` | int > 0 | liczba rozdziałów bez epilogu |

Na start: 17, 18, 22, 37, 38, 30, 36 (tomy 1–7), wszystkie `"to be verified"`.

### `houses.json` (właściciel: 02), `is_sample: true`
| Pole | Typ |
|---|---|
| `id` | klucz domu |
| `points` | int ≥ 0 |

Na start: ravenclaw 431, gryffindor 412, slytherin 388, hufflepuff 365. Wszystkie cztery domy muszą wystąpić dokładnie raz.

### `characters.json` (właściciel: 03), minimum 100 rekordów
| Pole | Typ | Uwagi |
|---|---|---|
| `id` | slug | np. `hermione-granger` |
| `name` | str | pełne imię i nazwisko |
| `short_name` | str | etykieta w sieci relacji, np. „Hermione”. Musi być jednoznaczna: przy wspólnym nazwisku albo imieniu „Albus”, „Crouch Sr”, „Frank B.”, a w `note` pełne „Albus Dumbledore” |
| `initials` | str | 1–3 wielkie litery |
| `house` | klucz domu lub `null` | `null` = spoza czterech domów |
| `affiliation` | str lub `null` | np. „Durmstrang”, gdy `house` to `null` |
| `alias` | str lub `null` | przydomek albo pełne nazwisko, np. „Łapa” |
| `born` | str lub `null` | data słownie, np. „19 września 1979”; gdy źródło podaje przedział, dwa lata: „1979/1980” |
| `died` | str lub `null` | data słownie |
| `ancestry` | str lub `null` | |
| `occupation` | str lub `null` | zajęcie lub funkcja, krótko |
| `quidditch` | str lub `null` | pozycja i drużyna |
| `groups` | str lub `null` | organizacje, np. „Zakon Feniksa” |
| `patronus` | str lub `null` | |
| `animagus` | str lub `null` | postać zwierzęca |
| `boggart` | str lub `null` | tylko gdy źródło podaje konkretny kształt |
| `looks` | str lub `null` | włosy i oczy, krótko |
| `wand` | str lub `null` | drewno i długość |
| `wand_core` | str lub `null` | |
| `volumes` | list[int] | niepusta, rosnąco, bez powtórzeń |

Wymagany rekord `hermione-granger` (patrz `03`).

### `relations.json` (właściciel: 03)
| Pole | Typ | Uwagi |
|---|---|---|
| `id` | dwa slugi połączone `--` | `<source_id>--<target_id>`, np. `hermione-granger--draco-malfoy` |
| `source_id` | id postaci | przy `teacher` to nauczyciel |
| `target_id` | id postaci | |
| `type` | `friend` \| `family` \| `family_conflict` \| `teacher` \| `conflict` | `family`: krewni, powinowaci i małżeństwa zawarte w trakcie tomów; `family_conflict`: rodzina w konflikcie |
| `strength` | int 1–3 | |
| `note` | str | jedno zdanie własnymi słowami |

Para osób występuje najwyżej raz, niezależnie od kierunku. `source_id != target_id`.

### `spells.json` (właściciel: 04), minimum 20 rekordów
| Pole | Typ | Uwagi |
|---|---|---|
| `id` | slug | |
| `name` | str | |
| `category` | `defensive` \| `offensive` \| `utility` \| `transfiguration` \| `unforgivable` | etykiety PL w `04` |
| `effect_short` | str | ≤ 32 znaki, do spisu |
| `description` | str | 1–2 zdania, ≤ 220 znaków |
| `wand_path` | str | atrybut `d` ścieżki SVG w polu 380×150; ilustracyjny |
| `uses_by_volume` | list[int] | dokładnie 7 liczb ≥ 0: ile razy nazwa pada w tomie; `[]`, gdy brak źródła |
| `cast_by` | list[id postaci] | może być pusta |

### `potions.json` (właściciel: 04), minimum 6 rekordów
| Pole | Typ | Uwagi |
|---|---|---|
| `id` | slug | |
| `name` | str | |
| `effect` | str | |
| `appearance` | str | |
| `ingredients` | list[str] | może być pusta |
| `volumes` | list[int] | |
| `bottle` | `cone` \| `round` \| `square` | kształt naczynia |
| `color` | str | `#RRGGBB`, kolor płynu |

### `places.json` (właściciel: 05; tworzy go 01)
| Pole | Typ | Uwagi |
|---|---|---|
| `id` | slug | |
| `name` | str | angielska nazwa, np. „London” |
| `lat`, `lon` | float | stopnie dziesiętne, WGS84 |
| `role` | str | krótko, co tu kręcono, np. „wiadukt kolejowy” |
| `in_film` | str | co się tu działo w filmach, ≤ 220 znaków |
| `on_site` | str | czym miejsce jest naprawdę, ≤ 240 znaków |
| `photo` | str lub `null` | plik w `static/places/`, np. `glenfinnan.jpg` |
| `photo_alt` | str lub `null` | co widać na zdjęciu, ≤ 120 znaków |
| `photo_author` | str lub `null` | autor tak, jak podaje Wikimedia Commons |
| `photo_license` | str lub `null` | np. `CC BY-SA 4.0` |
| `photo_license_url` | str lub `null` | adres treści licencji |
| `photo_url` | str lub `null` | adres strony pliku w Wikimedia Commons |
| `films` | list[str] | wartości z `"1"`–`"6"`, `"7.1"`, `"7.2"`; może być pusta, gdy nie ma źródła |
| `label_side` | `left` \| `right` | po której stronie punktu stoi etykieta |
| `label_dy` | int | przesunięcie etykiety w pionie, px |
| `route_order` | int lub `null` | pozycja w trasie domyślnej (1–9) |

Lista miejsc i trasa domyślna są w `05`.

### `quiz.json` (właściciel: 06)
| Pole | Typ | Uwagi |
|---|---|---|
| `id` | slug | |
| `text` | str | scena, nie pytanie wprost o cechę |
| `answers` | list | dokładnie 4 elementy |
| `answers[].id` | slug | unikalny w pytaniu |
| `answers[].text` | str | ≤ 60 znaków |
| `answers[].primary` | `courage` \| `wisdom` \| `loyalty` \| `ambition` | |
| `answers[].secondary` | cecha lub `null` | różna od `primary` |

Dokładnie 7 pytań. W każdym pytaniu każda z czterech cech jest `primary` dokładnie raz.

### `data/geo/uk_ie.json` (właściciel: 01)
```json
{ "source": "Natural Earth 1:10m Admin 0, domena publiczna", "box": [470, 520],
  "projection": { "lon_min": -11.0, "lon_max": 2.0, "lat_min": 49.8, "lat_max": 59.0 },
  "paths": ["M ... Z", "..."] }
```

## Walidacja (`km/data.py`)

Wczytanie każdego zbioru waliduje go. Błąd podnosi `DataError` z komunikatem w formacie:

```
data/<plik>.json, rekord "<id>": <co jest nie tak>
```

Sprawdzane reguły:
1. Poprawny JSON i kształt `{meta, items}`.
2. Obecność i typy pól z tabel powyżej. Nieznane pola to błąd.
3. Unikalne `id` i poprawny format sluga.
4. Odwołania istnieją: `relations.*_id` → `characters`; `spells.cast_by` → `characters`.
5. Klucze domów, numery tomów, typy relacji, kategorie i cechy należą do dozwolonych zbiorów.
6. Reguły szczególne: 7 liczb w `uses_by_volume`; para relacji raz; 4 domy w `houses`; 7 pytań i 4 różne cechy główne w każdym pytaniu; `secondary != primary`; `color` jako `#RRGGBB`.
7. `source` niepuste.
8. Pola `photo*` w `places` są wszystkie wypełnione albo wszystkie `null`, a plik `photo` istnieje (plik sprawdza `tests/test_map.py`).

**Puste pola w danych startowych.** Rekord z `source` równym `"to be verified"` może nie mieć wartości w polach: `characters.volumes`; `relations.strength`, `note`; `spells.category`, `description`, `wand_path`, `uses_by_volume`; `potions.effect`, `appearance`, `color`; `places.in_film`, `on_site`. Brak zapisuje się jako `[]` w polach listowych i `null` w pozostałych. To wyjątek tymczasowy:
- właściciel zbioru (02–06) uzupełnia te pola i sprawdza to testem swojej strony;
- w kroku 7 (integracja) wyjątek znika z `km/data.py` i z tego pliku.

Minimalne liczności z tabel powyżej (np. 100 postaci, 20 zaklęć) **nie są** regułą walidacji `km/data.py`, bo zalążki z `01` są mniejsze. Sprawdzają je testy stron właścicieli zbiorów (np. `tests/test_characters.py`).

Aplikacja przy `DataError` pokazuje `st.error` z komunikatem i nie renderuje strony, ale nagłówek i nawigacja działają.

Funkcje: `load_volumes()`, `load_houses()`, `load_characters()`, `load_relations()`, `load_spells()`, `load_potions()`, `load_places()`, `load_quiz()`, `load_geo()`. Każda zwraca `(items, meta)` i jest opakowana w `st.cache_data`. Walidacja jest w osobnych czystych funkcjach testowanych bez Streamlita.

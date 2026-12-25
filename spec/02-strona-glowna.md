# 02. Strona główna

Wymaga ukończonego `01`.

## Pliki

`views/home.py`, `km/components/bookshelf.py`, `km/components/house_vials.py`, `km/components/envelope.py`, `km/components/mini_map.py`, `data/volumes.json`, `data/houses.json`, `tests/test_home.py`.

## Cel

Wejście do aplikacji. W ciągu kilku sekund widać, co tu jest, i są trzy drogi dalej: filtr tomu, quiz, mapa. Do tego wyszukiwarka.

## Układ (1600 px)

Dwie kolumny pod nagłówkiem:
- **Treść** (szerokość reszty okna, ok. 1090 px, marginesy 40 px).
- **Panel mapy** (510 px), tło gradient `d` → `dd` od góry do dołu, przyklejony do prawej krawędzi okna i rozciągnięty na całą wysokość od nagłówka w dół.

Od 1280 px szerokości cała strona mieści się bez przewijania w oknie o wysokości od 880 px. Książki, probówki, mapa i odstępy rosną razem z wysokością okna, aż do rozmiarów podanych niżej. W niższym oknie strona się przewija.

Poniżej 1280 px panel mapy przechodzi pod treść i zajmuje pełną szerokość.

### Lewa kolumna, od góry

1. **Nagłówek strony:** H1 „Co dziś otwieramy?” (kolor `t`). Pod nim linia 16 px: „**N** postaci, **N** zaklęć i eliksirów, **N** miejsc na mapie”. Liczby są pogrubione w kolorze `t`, wyliczone z danych i z uwzględnieniem filtru `volume` (miejsca nie są filtrowane). Po prawej, w tym samym rzędzie: pole wyszukiwania 320 px, pigułka, ikona `search`, placeholder „Szukaj postaci lub zaklęcia”.
2. **Półka z tomami:** H2 „Półka z tomami”, opis „Im grubszy tom, tym więcej rozdziałów. Kliknij grzbiet, żeby filtrować cały dashboard.”, potem komponent półki.
3. **Dwie karty obok siebie:** „Punkty domów” (lewa, ok. 45%) i koperta z zaproszeniem do quizu (prawa).

### Prawy panel

H2 „Gdzie kręcono magię” (`on_dark`), podtytuł „Plany filmowe w Wielkiej Brytanii”, mini mapa, pod nią lista wszystkich 9 miejsc trasy domyślnej (`route_order` różne od `null`) od północy: nazwa (600, `on_dark`) po lewej, `role` po prawej, separatory 1 px `on_dark` z przezroczystością 15%.

## Półka z tomami (kluczowy element)

Kodowanie danych:
- **Szerokość grzbietu = `chapters × k`**, gdzie `k` dobierasz tak, żeby półka z dekoracjami mieściła się w kolumnie (przy 1600 px `k ≈ 4,15 px`). Wszystkie książki mają tę samą wysokość (195–250 px, zależnie od wysokości okna). Słupki o różnych wysokościach są **wykluczone**.
- Odstęp między książkami 5 px. Książki stoją na listwie półki (12 px, gradient `wood`, cień pod spodem).

Wygląd grzbietu:
- Kolor okładki to jeden z 4 odcieni pochodnych od motywu (`t`, `d`, `dd`, rozjaśnione `t`), przypisanych cyklicznie. Odcienie są ozdobą i nic nie znaczą.
- Cieniowanie boków dające wypukłość (gradient poziomy: ciemniej przy krawędziach).
- Podwójne cienkie linie w kolorze `a` przy górze i przy dole grzbietu.
- `short_title` pionowo (od dołu do góry), Gelasio 700, `on_dark`, w dwóch wierszach, gdy ma dwa słowa.
- Liczba rozdziałów na dole grzbietu, Gelasio 700, 20 px, kolor `a`.
- Na prawym końcu półki: świeca z płomieniem `#E8B23A` i mała fiolka z płynem w kolorze `t`. Obie są dekoracją, `aria-hidden`.

Zachowanie:
- Najechanie lub fokus wysuwa książkę o 6 px w górę (przejście 150 ms).
- Kliknięcie ustawia `volume`. Ponowne kliknięcie tego samego tomu zdejmuje filtr.
- Wybrana książka zostaje wysunięta i ma `aria-pressed="true"`.
- Gdy filtr jest aktywny, nad półką widać plakietkę „Filtr: <short_title>” z przyciskiem „Wyczyść”.
- Każda książka to `<button aria-label="<short_title>, <N> rozdziałów">`. Strzałki lewo/prawo przenoszą fokus między książkami, Enter/Spacja wybiera.

Komponent v2 zwraca kliknięcie przez `setTriggerValue('picked', id)`. JS rysuje całość od nowa przy każdym przebiegu (najpierw czyści kontener).

## Punkty domów

- Cztery pionowe probówki (szerokość ok. 58 px, wysokość 130–190 px zależnie od wysokości okna, proporcje stałe, zaokrąglone dno), kolejność malejąco po `points`.
- Wypełnienie kolorem `c` domu. Skala od zera, pełna probówka = 500 punktów. Wysokość płynu = `points / 500` wysokości wnętrza.
- Wartość liczbowa nad probówką (600, 17 px, `ink`), nazwa domu pod nią (15 px, `ink`).
- Podpis pod wykresem (12,5 px, `ink2`): „Dane przykładowe, pełna fiolka to 500 punktów” (pierwsza część tylko przy `is_sample: true`).
- Grupa ma `role="img"` i `aria-label` z wszystkimi wartościami.

## Koperta

- Karta-list (tło `card`, obramowanie `line`) wystaje z koperty (kolor `#EADFC0`, klapy jako trójkąty SVG).
- Na liście: H2 „Do którego domu należysz?” (kolor `t`, wyśrodkowany) i opis „Siedem pytań od Tiary Przydziału. Wynik zmieni motyw strony.”
- Na środku koperty pieczęć: koło 84 px w kolorze `t` z ikoną bieżącego domu w kolorze białym. Pod nią „Złam pieczęć i zacznij quiz” (600, kolor `d`).
- Pieczęć i napis to **jeden** `<button>`. Kliknięcie: `st.switch_page("views/quiz.py", query_params=...)`.

## Wyszukiwarka

- Szuka bez rozróżniania wielkości liter i polskich znaków (np. „hermiona” i „Hermióna” znajdą „Hermiona”) w `name` postaci, zaklęć i eliksirów.
- Wyniki (najwyżej 8) w liście pod polem, każdy z plakietką typu: „Postać”, „Zaklęcie”, „Eliksir”.
- Wybór postaci ustawia `character_id` i otwiera Postacie. Wybór zaklęcia lub eliksiru ustawia `spell_id` (eliksir: `potion:<id>`) i otwiera Zaklęcia.
- Brak wyników: „Nie ma takiej postaci ani zaklęcia”.

## Mini mapa

- Ląd z `load_geo()` w kolorze `on_dark` z przezroczystością 12%, linia brzegowa `on_dark` 25%.
- Punkty wszystkich 9 miejsc trasy domyślnej (te same co na liście) jako małe koła w kolorze `a` z poświatą; trasa jako kropkowana linia `a` w kolejności `route_order`.
- Etykiety 12,5 px `on_dark`, rozmieszczone według `label_side` i `label_dy`. Etykiety nie nachodzą na siebie ani na punkty.
- Kliknięcie punktu albo wiersza listy ustawia `place_id` i otwiera Mapę miejsc.

## Kryteria odbioru

- [ ] Stosunek szerokości najgrubszego i najcieńszego grzbietu wynosi 38:17 (±2%).
- [ ] Wszystkie grzbiety mają tę samą wysokość.
- [ ] Wybrany tom przetrwa przejście na Postacie i powrót; liczby pod H1 zmieniają się po wyborze tomu.
- [ ] Półkę da się w całości obsłużyć klawiaturą; czytnik odczytuje np. „Czara Ognia, 37 rozdziałów”.
- [ ] Probówki: wysokość płynu proporcjonalna do punktów (test na danych komponentu), Gryffindor czerwony w każdym z 4 motywów.
- [ ] Koperta prowadzi do quizu.
- [ ] Wyszukanie „herm” pokazuje Hermionę; wybór otwiera jej kartę na stronie Postacie.
- [ ] Etykiety mini mapy nie nachodzą na siebie przy 1280 i 1600 px.
- [ ] Przy 1280 px brak poziomego przewijania.
- [ ] Od 1280 px szerokości i 880 px wysokości okna brak pionowego przewijania, także z aktywnym filtrem tomu.

# 03. Postacie

Wymaga ukończonego `01`.

## Pliki

`views/characters.py`, `km/components/relation_graph.py`, `km/components/character_card.py`, `data/characters.json`, `data/relations.json`, `tests/test_characters.py`.

## Cel

Wybierasz osobę i widzisz, z kim i jak jest związana. Klikając kolejne osoby w sieci, wędrujesz po świecie bez wracania do listy.

## Układ (1600 px)

**Górny rząd:** H1 „Postacie”, pod nim „Wybierz osobę, żeby zobaczyć jej relacje i kartę”. Po prawej filtry-pigułki: „Wszystkie domy”, „Gryffindor”, „Slytherin”, „Ravenclaw”, „Hufflepuff”. Każda pigułka domu ma kropkę 10 px w kolorze `c`. Aktywna pigułka ma tło `d` i tekst `on_dark`, nieaktywne tło `card` i obramowanie `line`.

**Pod spodem trzy kolumny:**
1. **Lista, 292 px:** pole „Szukaj postaci”, pod nim przewijana lista (`km/components/pick_list.py` z fundamentu, wysokość do dołu okna), alfabetycznie po `name` (`sort_key_pl`). Wiersz: koło 36 px w kolorze `c` domu (albo `neutral`) z inicjałami (600, kolor `on_c` domu, na `neutral` biały), obok imię i nazwisko (600, 16 px) i dom (`ink2`, 14 px). Separatory `line`. Wybrany wiersz: tło `card`, obwódka 2 px `t`, promień 12 px.
2. **Sieć relacji, reszta szerokości:** H2 „Sieć relacji” i legenda typów relacji, oba wyśrodkowane nad siecią, pod nimi komponent sieci.
3. **Karta, 372 px:** karta kolekcjonerska, od góry tytułu „Sieć relacji” do dołu listy postaci. Wiersze rosną razem z kartą, najwyżej do 50 px, a tomy stoją na dole.

Przewija się tylko lista, strona nie (`zasady.md` §6). Pole sieci bierze największy rozmiar, który mieści się w kolumnie i w wysokości okna.

Odstęp między kolumnami: 56 px, poniżej 1536 px 48 px, od 1280 do 1439 px 32 px (lista 252 px, karta 356 px). Poniżej 1280 px karta przechodzi pod sieć. Poniżej 1000 px lista ma 252 px. Poniżej 900 px wszystko jest w jednej kolumnie.

## Sieć relacji (komponent v2, SVG)

Zawartość:
- Wybrana osoba w środku: koło 88 px w kolorze `c` z inicjałami (Gelasio 700, 34 px, kolor `on_c` domu, na `neutral` biały) i jasną obwódką 5 px.
- Bezpośrednie relacje dookoła: koła 44 px z pierwszą literą `short_name` (kolor `on_c` domu tej osoby, na `neutral` biały), etykieta `short_name` (15 px, `ink`) **na zewnątrz okręgu**, nigdy na linii.
- Najwyżej **12** relacji. Przy większej liczbie zostają najsilniejsze (`strength` malejąco, potem alfabetycznie), a pod siecią jest napis „Ukryto N słabszych relacji”. Stoi w miejscu opisu relacji i znika, gdy opis się pojawia.
- Relacje między osobami z obwodu: linie 1,5 px w kolorze `line`, pod głównymi liniami.

Kodowanie:
- **Typ relacji = znaczek w połowie linii** (czytelny bez koloru): koło 26 px (tło `card`, obwódka `ink`) z ikoną 16 px: przyjaciel albo sojusznik `heart`, rodzina `home`, nauczyciel `book`, konflikt `close`. Rodzina w konflikcie (`family_conflict`) ma na linii dwa znaczki obok siebie, `home` i `close`, i opis „rodzina i konflikt”. Wszystkie linie są ciągłe, w kolorze `ink` z przezroczystością 80%, o grubości 1 + `strength` × 0,5 px.
- Legenda nad siecią: odcinek linii ze znaczkiem i podpisem „przyjaciel albo sojusznik” („friend or ally”), „rodzina”, „nauczyciel”, „konflikt”, w jednym wierszu od 1280 px.
- Gdy w środku jest nauczyciel, jego uczeń ma w opisie typ „uczeń” (znaczek bez zmian).
- Kolor koła = dom (`c`), `neutral` dla osób spoza domów.

Rozkład:
- **Deterministyczny**: ta sama osoba zawsze daje ten sam obraz. Osoby z obwodu leżą na okręgu, pogrupowane po typie (przyjaciele, rodzina, rodzina w konflikcie, nauczyciele, konflikty), w grupie alfabetycznie. Pierwszy kąt zaczyna się od góry. Bez symulacji fizycznej.
- Promień okręgu dobrany tak, żeby etykiety mieściły się w polu komponentu.

Zachowanie:
- Kliknięcie koła, etykiety albo znaczka ustawia `character_id`: nowa osoba trafia do środka, karta i lista się aktualizują.
- Najechanie lub fokus na kole: pozostałe węzły i linie przygasają do 25%, a pod siecią pojawia się `note` relacji.
- Koła to `<button>` z `aria-label="<name>, <typ relacji>"`. Tab przechodzi po kołach w kolejności rozkładu.
- Komponent zawiera ukrytą wizualnie listę relacji dla czytników ekranu.

## Karta postaci (komponent v2 albo HTML w `st.html`)

- Tło gradient `d` → `dd`, promień 20 px, wewnętrzna ramka 2 px w kolorze `a` z marginesem 10 px.
- Pole portretowe (łuk u góry, 96×96 px, tło `t` przyciemnione) z inicjałami (Gelasio 700, 36 px, `on_dark`), obok niego imię i nazwisko. Przy najwyżej 5 wierszach pole jest duże (200 px szerokości, 176–290 px wysokości, inicjały 64 px) i stoi nad nazwiskiem, żeby karta nie była pusta. **Bez zdjęć i podobizn.**
- Imię i nazwisko (Gelasio 700, 24 px, `on_dark`), pod nim dom albo `affiliation`.
- Wiersze etykieta/wartość z separatorami: Znany też jako, Urodziny, Śmierć, Pochodzenie, Zajęcie, Quidditch, Należy do, Patronus, Animag, Bogin, Wygląd, Różdżka, Rdzeń. Wiersze bez wartości są pominięte.
- Na dole „Występuje w tomach”: 7 kwadratów 36 px z numerami 1–7. Obecne: tło jasne, tekst `ink`. Nieobecne: przygaszone do 30%. Każdy kwadrat ma `aria-label="Tom N: występuje|nie występuje"`.
- Na samym dole podpis „Source: Harry Potter Wiki (Fandom)” (12,5 px) z odnośnikiem do strony tej osoby (pierwszy adres tej wiki z pola `source`). Dotyczy danych na karcie, nie relacji. Rekord z innym źródłem nie ma podpisu.

## Zachowanie strony

- Domyślnie wybrany jest `harry-potter`.
- Filtr domu (`character_house_filter`), wyszukiwarka i `volume` (postać musi mieć ten tom w `volumes`) zawężają listę.
- Jeśli wybrana osoba wypadnie z listy, karta i sieć zostają bez zmian.
- Aktywny filtr tomu jest widoczny jako mała otwarta książka (204×84 px) obok tytułu strony: „Tom” i numer, `short_title`, krzyżyk na rogu. Cała książka jest przyciskiem „Zamknij tom <short_title>”, który zdejmuje filtr. Opis pod H1 zmienia się wtedy na „Postacie z wybranego tomu”. Układ się nie przesuwa.
- Pusta lista: „Nikt nie pasuje do filtrów” i przycisk „Wyczyść filtry” (czyści dom, wyszukiwanie i `volume`).

## Dane

Uzupełnij `characters.json` do co najmniej 100 osób, a `relations.json` tak, żeby każda postać miała przynajmniej 1 relację. Rekord wymagany, `"to be verified"`:

- `hermione-granger`: Hermiona Granger, Gryffindor, urodzona 19 września 1979, rodzina mugolska, patronus wydra, różdżka z winorośli 10¾ cala, rdzeń z włókna smoczego serca, tomy 1–7.
- Jej relacje: przyjaźń z Harrym, Ronem, Ginny, Luną, Neville'em, Hagridem i Wiktorem Krumem (Krum: `house: null`, `affiliation: "Durmstrang"`); konflikt z Draco; nauczyciele Snape i McGonagall. To relacje wymagane, może ich być więcej.

Opisy relacji (`note`) piszesz własnymi słowami, bez cytatów.

## Kryteria odbioru

- [ ] Lista, sieć i karta zawsze pokazują tę samą osobę.
- [ ] Da się przejść Harry → Hermiona → Draco samym klikaniem w sieć.
- [ ] Osoba z najmniejszą liczbą relacji i osoba z 12 relacjami wyglądają poprawnie (zrzuty).
- [ ] Osoba z ponad 12 relacjami pokazuje 12 i napis o ukrytych.
- [ ] Dwukrotne narysowanie tej samej osoby daje identyczne współrzędne (test na funkcji rozkładu).
- [ ] Typ relacji jest czytelny na zrzucie w odcieniach szarości.
- [ ] Etykiety nie przecinają linii ani innych etykiet (test geometryczny na wyniku funkcji rozkładu).
- [ ] Od 1280×880 px brak pionowego przewijania strony dla każdej postaci.
- [ ] Test: każda relacja wskazuje istniejące postacie, para występuje raz.
- [ ] Test: `characters.json` ma co najmniej 100 rekordów i każda postać ma co najmniej 1 relację.
- [ ] Skala: na wygenerowanych danych (fixture `data_dir`, 300 postaci, 600 relacji) strona renderuje się w `AppTest` w mniej niż 3 s, a lista ma stałą liczbę widżetów Streamlita, niezależną od liczby postaci. Wygenerowane rekordy żyją tylko w teście, nie w `data/`.

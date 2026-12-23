# 04. Zaklęcia i eliksiry

Wymaga ukończonego `01`.

## Pliki

`views/spells.py`, `km/components/spellbook.py`, `km/components/potion_shelf.py`, `data/spells.json`, `data/potions.json`, `tests/test_spells.py`.

## Cel

Przeglądanie zaklęć jak w księdze: opis, ruch różdżki i to, jak często zaklęcie pojawia się w kolejnych tomach. Eliksiry stoją na półce i otwierają się w tej samej księdze.

## Układ (1600 px)

1. **Górny rząd:** H1 „Zaklęcia i eliksiry”, opis „Przewracaj strony księgi albo wybierz fiolkę z półki”. Po prawej filtry-pigułki kategorii, tworzone z danych w tej kolejności: „Wszystkie”, „Obronne” (`defensive`), „Użytkowe” (`utility`), „Transmutacja” (`transfiguration`), „Niewybaczalne” (`unforgivable`). Kategoria bez zaklęć nie ma pigułki.
2. **Środkowy rząd:** otwarta księga (ok. 1150 px) i obok „Spis zaklęć” (330 px).
3. **Dolny rząd:** H2 „Półka z eliksirami”, 6 naczyń na drewnianej półce na całą szerokość, nazwy pod półką.

Przy 1280 px, gdy brakuje miejsca, spis przechodzi pod księgę.

## Księga (komponent v2)

- Oprawa: prostokąt w kolorze `d`, promień 20 px, 18 px widocznej oprawy dookoła stron.
- Dwie kremowe strony (`card`), przy grzbiecie gradient cienia (ok. 90 px, `#E9DDBF` → przezroczysty) i pionowa linia grzbietu.
- Pod księgą przyciski „← Poprzednie” i „Następne →” (drugorzędne) oraz pozycja „N z M”.

**Lewa strona, zaklęcie:**
- Kategoria (Inter 500, 15 px, kolor `t`), np. „Zaklęcie obronne”.
- Nazwa (Gelasio 700, 34 px, kolor `d`).
- `description` (16 px, `ink`, interlinia 1,5).
- H3 „Ruch różdżki” (Gelasio 700, 20 px, kolor `d`) i rysunek: `wand_path` jako kropkowana linia (kropki 4 px co 10 px, kolor `t`), punkt startowy jako koło 10 px z podpisem „start”, koniec jako czteroramienna gwiazdka w kolorze `a`. Podpis 12,5 px `ink2`: „Rysunek poglądowy”.

**Prawa strona, zaklęcie:**
- H3 „Użycia w kolejnych tomach”.
- Wykres „łodyg”: oś pozioma od zera, 7 pozycji I–VII. Dla wartości > 0: pionowa łodyga 2 px w kolorze `t` i czteroramienna gwiazdka 16 px na szczycie, wartość nad gwiazdką (600, 15 px). Dla 0: mała szara kropka na osi i wartość „0”. Wysokość proporcjonalna do maksimum w danym zaklęciu; gdy wszystkie wartości to 0, oś stoi pusta z kropkami.
- Pod wykresem „Dane przykładowe” przy `is_sample: true`.
- H3 „Kto je rzuca”: pigułki z `short_name` postaci. Kliknięcie ustawia `character_id` i otwiera Postacie. Pusta lista: „Brak danych”.

**Eliksir w księdze:**
- Lewa strona: „Eliksir”, nazwa, `effect`, „Wygląd”: `appearance`.
- Prawa strona: „Składniki” (lista) i „Występuje w tomach” (7 kwadratów jak na karcie postaci).
- Powrót do zaklęć: wybór pozycji w spisie.

## Spis zaklęć

- H2 „Spis zaklęć”. Lista alfabetyczna (`sort_key_pl`), przewijana, wysokość równa księdze, zbudowana na `km/components/pick_list.py` z fundamentu.
- Wiersz: nazwa (600, 16 px) i `effect_short` (`ink2`, 14 px). Wybrany wiersz: tło `card`, obwódka 2 px `t`, promień 12 px.
- Wiersze to przyciski; strzałki góra/dół przenoszą fokus.

## Półka z eliksirami (komponent v2)

- Sześć naczyń w równych odstępach na listwie `wood`. Trzy kształty: `cone` (kolba stożkowa), `round` (kolba kulista), `square` (butelka prostokątna). Szyjka z korkiem `#8A6438`, kontur 3 px `#8C7A57`.
- Płyn w kolorze `color` z dwoma jasnymi bąbelkami i pionowym refleksem. Poziom płynu jest ozdobą (stały, ok. 65%) i **nie jest podpisany jako miara**.
- Nazwa pod półką (16 px, `ink`).
- Najechanie lub fokus unosi naczynie o 4 px. Kliknięcie otwiera eliksir w księdze. Każde naczynie to `<button aria-label="<name>">`.

## Zachowanie

- Domyślnie otwarte jest `expecto-patronum`.
- Filtr kategorii i `volume` (zaklęcie musi mieć `uses_by_volume[volume-1] > 0`) zawężają spis. „Poprzednie” i „Następne” chodzą po zawężonej liście, cyklicznie.
- Jeśli otwarte zaklęcie wypadnie z filtra, otwiera się pierwsze z listy.
- Pusta lista: „Żadne zaklęcie nie pasuje do filtrów” i przycisk „Wyczyść filtry”.
- `spell_id` w formacie `potion:<id>` otwiera eliksir (ustawia go wyszukiwarka ze strony głównej).

## Dane

Uzupełnij `spells.json` do co najmniej 20 zaklęć, w tym: Accio (przywołuje przedmioty), Alohomora (otwiera zamki), Expecto Patronum (wyczarowuje patronusa), Expelliarmus (rozbraja przeciwnika), Lumos (zapala światło), Obliviate (wymazuje wspomnienia), Protego (tworzy tarczę), Wingardium Leviosa (unosi przedmioty). Liczby użyć są ilustracyjne (`is_sample: true` w `meta`).

`potions.json`: Eliksir Wielosokowy (`cone`), Felix Felicis (`round`), Amortencja (`square`), Veritaserum (`round`), Wywar Tojadowy (`cone`), Wywar Żywej Śmierci (`square`).

## Kryteria odbioru

- [ ] Spis, przyciski „Poprzednie/Następne” i filtry zawsze prowadzą do spójnego stanu (ta sama pozycja zaznaczona w spisie i otwarta w księdze).
- [ ] Najdłuższa nazwa i najdłuższy opis w danych mieszczą się na stronie bez ucinania (zrzut przy 1280 px).
- [ ] Zaklęcie z samymi zerami nie psuje wykresu (test i zrzut).
- [ ] Postać z „Kto je rzuca” otwiera jej kartę na stronie Postacie.
- [ ] Kliknięcie fiolki otwiera eliksir; wybór w spisie wraca do zaklęcia.
- [ ] Przy 1280 px brak poziomego przewijania.

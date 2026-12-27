# 04. Zaklęcia i eliksiry

Wymaga ukończonego `01`.

## Pliki

`views/spells.py`, `km/components/spellbook.py`, `km/components/potion_shelf.py`, `data/spells.json`, `data/potions.json`, `tests/test_spells.py`.

## Cel

Przeglądanie zaklęć jak w księdze: opis, ruch różdżki i to, jak często zaklęcie pojawia się w kolejnych tomach. Eliksiry stoją w szafce i otwierają się w tej samej księdze.

## Układ

Układ zaakceptował właściciel na makiecie (lokalnie, poza gitem): `raporty/zrzuty/propozycja-04/` (`zaklecie-1920.png`, `eliksir-1920.png`, `zaklecie-1280.png`, `eliksir-1280.png`). Makieta rozstrzyga o wyglądzie i proporcjach. Jej treść (opisy, liczby, składniki, postacie, kształt ruchu różdżki) to wypełniacz: nie przepisuj jej do danych bez sprawdzenia.

1. **Górny rząd:** H1 „Zaklęcia i eliksiry”, opis „Przewracaj strony księgi albo wybierz fiolkę z półki”. Po prawej filtry-pigułki kategorii, tworzone z danych w tej kolejności: „Wszystkie”, „Obronne” (`defensive`), „Ofensywne” (`offensive`: zaklęcia rzucane na przeciwnika, żeby go zranić, unieruchomić albo ośmieszyć), „Użytkowe” (`utility`), „Transmutacja” (`transfiguration`), „Niewybaczalne” (`unforgivable`). Kategoria bez zaklęć nie ma pigułki.
2. **Od 1536 px szerokości, trzy kolumny równej wysokości:** „Spis zaklęć” (300 px), otwarta księga (reszta miejsca), szafka z eliksirami (340 px). Odstęp 32 px.
3. **Od 1280 do 1535 px:** spis (270 px) po lewej na całą wysokość, obok niego księga, a pod księgą półka z eliksirami w jednym rzędzie (148 px). Odstęp 24 px.
4. Od 1280×880 px strona mieści się w oknie bez przewijania (`zasady.md` §6), także z filtrem tomu, najdłuższym opisem i eliksirem o najdłuższej liście składników. Przewija się tylko spis. Księga i spis rosną z wysokością okna.
5. Poniżej 1280 px spis przechodzi nad księgę albo zostaje obok, jeśli się mieści, i strona może się przewijać. Poniżej 900 px wszystko stoi w jednej kolumnie.

**Filtr tomu** (`volume`): ta sama mała otwarta książka co na Postaciach (`volume_book` z `km/ui.py`), między tytułem a pigułkami. Tytuł tomu nie wychodzi poza kartkę. Opis pod H1 zmienia się wtedy na „Zaklęcia z wybranego tomu”.

## Księga (komponent v2)

- Oprawa: prostokąt w kolorze `d`, promień 20 px, 18 px widocznej oprawy dookoła stron.
- Dwie kremowe strony (`card`), przy grzbiecie gradient cienia (ok. 90 px, `#E9DDBF` → przezroczysty) i pionowa linia grzbietu.
- Przewracanie stron w dolnych rogach kartek: po lewej „← <nazwa poprzedniego>” i przy grzbiecie pozycja „N z M”, po prawej „<nazwa następnego> →” (500, 15 px, kolor `t`). To przyciski z `aria-label` „Poprzednie zaklęcie: <nazwa>” i „Następne zaklęcie: <nazwa>”. Gdy na liście jest jedno zaklęcie, ich nie ma. Eliksir ma takie same przełączniki („Poprzedni eliksir: <nazwa>”, „Następny eliksir: <nazwa>”) i pozycję „N z M”; chodzą cyklicznie w kolejności z szafki, bez względu na filtry.

**Lewa strona, zaklęcie:**
- Kategoria (Inter 500, 15 px, kolor `t`), np. „Zaklęcie obronne”.
- Nazwa (Gelasio 700, 34 px, kolor `d`).
- `description` (16 px, `ink`, interlinia 1,5).
- H3 „Ruch różdżki” (Gelasio 700, 20 px, kolor `d`) i rysunek: `wand_path` jako kropkowana linia (kropki 4 px co 10 px, kolor `t`), punkt startowy jako koło 10 px z podpisem „start”, koniec jako czteroramienna gwiazdka w kolorze `t`. Podpis 12,5 px `ink2`: „Rysunek poglądowy”.

**Prawa strona, zaklęcie:**
- H3 „Wzmianki w kolejnych tomach” („Mentions in each book”): ile razy nazwa zaklęcia pada w tekście książki.
- Wykres „łodyg”: oś pozioma od zera, 7 pozycji 1–7. Dla wartości > 0: pionowa łodyga 2 px w kolorze `t` i czteroramienna gwiazdka 16 px na szczycie, wartość nad gwiazdką (600, 15 px). Dla 0: mała szara kropka na osi i wartość „0”. Wysokość proporcjonalna do maksimum w danym zaklęciu; gdy wszystkie wartości to 0, oś stoi pusta z kropkami.
- Pod wykresem podpis źródła z odnośnikiem do Tableau (tylko gdy `source` rekordu zawiera ten adres), a przy `is_sample: true` „Dane przykładowe”. Zaklęcie bez liczb (`uses_by_volume: []`) ma „Brak danych” zamiast wykresu.
- H3 „Kto je rzuca”: pigułki z `short_name` postaci. Kliknięcie ustawia `character_id` i otwiera Postacie. Pusta lista: „Brak danych”.

**Eliksir w księdze:**
- Lewa strona: „Eliksir”, nazwa, `effect`, „Wygląd”: `appearance`, pod spodem powiększone naczynie tego eliksiru (rysunek ten sam co w szafce), które wypełnia stronę do stopki, tak jak ruch różdżki przy zaklęciu.
- Prawa strona: „Składniki” (lista) i „Występuje w tomach” (7 kwadratów jak na karcie postaci).
- Powrót do zaklęć: wybór pozycji w spisie.

## Spis zaklęć

- H2 „Spis zaklęć”. Lista alfabetyczna (`sort_key_pl`), przewijana, sięga do dołu księgi (przy układzie z półką: do dołu półki), zbudowana na `km/components/pick_list.py` z fundamentu.
- Wiersz: nazwa (600, 16 px) i `effect_short` (`ink2`, 14 px). Wybrany wiersz: tło `card`, obwódka 2 px `t`, promień 12 px.
- Wiersze to przyciski; strzałki góra/dół przenoszą fokus.

## Szafka z eliksirami (komponent v2)

- Od 1536 px: drewniana szafka (rama i półki `wood`, ciemne wnętrze) z naczyniami po dwa na półce. Liczba półek wynika z liczby rekordów.
- Poniżej 1536 px: jedna listwa `wood` bez ramy i tła, wszystkie naczynia w rzędzie.
- Trzy kształty: `cone` (kolba stożkowa), `round` (kolba kulista), `square` (butelka prostokątna). Szyjka z korkiem `#8A6438`, kontur 3 px `#8C7A57`.
- Płyn w kolorze `color` z dwoma jasnymi bąbelkami i pionowym refleksem. Poziom płynu jest ozdobą (stały) i **nie jest podpisany jako miara**.
- Nazwa na jasnej etykiecie na froncie półki (500, 13 px, `ink` na `card`), jak na szufladach Strony głównej. Otwarty eliksir ma etykietę z obwódką `t` i `aria-pressed="true"`.
- Najechanie lub fokus unosi naczynie o 4 px, otwarte zostaje uniesione. Kliknięcie otwiera eliksir w księdze. Każde naczynie to `<button aria-label="<name>">`.

## Zachowanie

- Domyślnie otwarte jest `expecto-patronum`.
- Filtr kategorii i `volume` (zaklęcie musi mieć `uses_by_volume[volume-1] > 0`) zawężają spis. Przewracanie stron chodzi po zawężonej liście, cyklicznie. Szafka jest zawsze pełna, a otwarty eliksir zostaje otwarty. Przy wybranym tomie naczynia eliksirów, których w nim nie ma (`volumes`), są przygaszone do 30%, ale nadal klikalne; nazwa zostaje czytelna, a otwarte naczynie nie przygasa. Kategoria nie dotyczy eliksirów.
- Jeśli otwarte zaklęcie wypadnie z filtra, otwiera się pierwsze z listy.
- Pusta lista: „Żadne zaklęcie nie pasuje do filtrów” i przycisk „Wyczyść filtry” w miejscu spisu. W księdze zostaje ostatnio otwarte zaklęcie, bez przewracania stron.
- `spell_id` w formacie `potion:<id>` otwiera eliksir (ustawia go wyszukiwarka ze strony głównej).

## Dane

Uzupełnij `spells.json` do co najmniej 20 zaklęć, w tym: Accio (przywołuje przedmioty), Alohomora (otwiera zamki), Expecto Patronum (wyczarowuje patronusa), Expelliarmus (rozbraja przeciwnika), Lumos (zapala światło), Obliviate (wymazuje wspomnienia), Protego (tworzy tarczę), Wingardium Leviosa (unosi przedmioty). Liczby pochodzą ze zbioru „The Spells of Harry Potter” (Skyler Johnson, Tableau Public, 2016) z naszymi poprawkami (`raporty/zaklecia-tableau-lista.md`) i liczą wystąpienia nazwy w tekście, razem ze wzmiankami. Zero znaczy, że nazwa w tomie nie pada; steruje to filtrem tomu. `cast_by` zawiera tylko osoby, które potwierdza źródło; gdy rzucający jest nieznany, lista zostaje pusta. Uzupełnij też wszystkie pola `potions.json`, w tym `volumes`.

Właściciel zatwierdza dane przed commitem. Raport ma sekcję „Dane do akceptacji”: ponumerowana tabela zaklęć (nazwa, kategoria, skrót, opis, użycia w tomach, kto rzuca) i eliksirów (nazwa, działanie, wygląd, składniki, tomy), z zaznaczeniem pozycji, których agent nie jest pewien.

`potions.json`: Eliksir Wielosokowy (`cone`), Felix Felicis (`round`), Amortencja (`square`), Veritaserum (`round`), Wywar Tojadowy (`cone`), Wywar Żywej Śmierci (`square`).

## Kryteria odbioru

- [ ] Spis, przewracanie stron i filtry zawsze prowadzą do spójnego stanu (ta sama pozycja zaznaczona w spisie i otwarta w księdze).
- [ ] Najdłuższa nazwa i najdłuższy opis w danych mieszczą się na stronie bez ucinania (zrzut przy 1280 px).
- [ ] Zaklęcie z samymi zerami nie psuje wykresu (test i zrzut).
- [ ] Postać z „Kto je rzuca” otwiera jej kartę na stronie Postacie.
- [ ] Kliknięcie fiolki otwiera eliksir; wybór w spisie wraca do zaklęcia.
- [ ] Przy 1280 px brak poziomego przewijania.
- [ ] Przy 1280×880, 1600×900 i 1920×911 strona nie przewija się w pionie: domyślnie, z filtrem tomu, z najdłuższym opisem i z każdym eliksirem (test).
- [ ] Układ zgadza się z makietą przy 1280 i 1920 px.

# km-ux-critic, zadanie strony, runda r1

## Status

`gotowe z uwagami`: 9 uwag, w tym 2 ważne. Osiem ma oznaczenie `decyzja właściciela`, bo zmienia dane albo tekst ze specyfikacji. Żadna strona nie wygląda jak szablon. Prawie wszystkie uwagi dotyczą tekstów.

**Obejrzane:** wszystkie strony w 4 motywach przy 1600 px i w Gryffindorze przy 1280 px oraz wybrane stany z folderów `km-visual-qa-02-r1` do `-06-r1`. Pozostałe motywy, pytania 2–7 i wyniki oglądałem na arkuszach zbiorczych (pomniejszone zrzuty).

**Przeczytane:** wszystkie 85 opisów i skrótów zaklęć, wszystkie 598 opisów relacji, całe `places.json`, `potions.json` i `quiz.json`, wartości pól kart postaci (bez dat) oraz napisy w `views/` i `km/`.

**Własne zrzuty:** `raporty/zrzuty/km-ux-critic-strony-r1/`. Aplikację uruchomiłem na porcie 8517 tylko dla opisów relacji po najechaniu i zamknąłem. Port 8501 nietknięty.

### Uwagi z r0

| Nr | Uwaga | Wynik |
|---|---|---|
| 1 | opis relacji nie mówi, kto co zrobił | trzy przykłady z r0 naprawione, ale w 16 z 598 opisów **nadal występuje** (uwaga 3) |
| 2 | szuflada liczy eliksiry z tomu, a strona pokazuje wszystkie | naprawione |
| 3 | „filtrować cały dashboard” | naprawione |
| 4 | dwa wyglądy pola wyszukiwania | naprawione |
| 5 | opis Zaklęć nie reaguje na filtr tomu | naprawione |
| 6 | pusty start quizu | naprawione |
| 7 | po quizie otwarta osoba z innego domu | naprawione |
| 8 | tomy raz I–VII, raz cyframi | naprawione |
| 9 | nadtytuł w panelu mapy od małej litery | naprawione |

### Pierwsze wrażenie (przed lekturą specyfikacji stron)

| Strona | Co przyciąga wzrok | Co jest niejasne lub szablonowe |
|---|---|---|
| Home | regał, potem ciemny panel mapy | nic istotnego |
| Characters | koło z inicjałami w środku sieci | nic istotnego |
| Spells & Potions | otwarta księga i wykres | nic istotnego |
| Map of Places | mapa ze śladami, potem zdjęcie | „in the Philosopher's Stone” czyta się jak miejsce, nie jak tytuł filmu |
| Sorting Hat, start | cztery koła domów | nic istotnego |
| Sorting Hat, pytanie i wynik | tekst pytania, nazwa domu | nic istotnego |

### Ocena według `spec/zasady.md` §14

| Punkt | Home | Characters | Spells & Potions | Map of Places | Sorting Hat |
|---|---|---|---|---|---|
| 1. Tekst mówi coś konkretnego | uwaga 8 | uwagi 2, 3, 4 | uwaga 5 | uwagi 1, 6 | uwaga 7 |
| 2. Opisy nie są z jednej formy | dobrze | dobrze | dobrze | dobrze | dobrze |
| 3. Brak elementów spoza specyfikacji | dobrze | dobrze | dobrze | dobrze | dobrze |
| 4. Nie widać domyślnego Streamlita | dobrze | dobrze | dobrze | dobrze | dobrze |
| 5. Ikony tylko z projektu | dobrze | dobrze | dobrze | dobrze | dobrze |
| 6. Jeden główny element | regał | sieć | księga | mapa | pytanie |
| 7. Efekty tylko ze specyfikacji | dobrze | dobrze | dobrze | dobrze | dobrze |
| 8. To samo wygląda i nazywa się tak samo | dobrze | dobrze | uwaga 9 | dobrze | dobrze |

- **Home:** dobra. Napisy są krótkie i naturalne. Do poprawy jest tylko zdanie przy wybranym tomie.
- **Characters:** dobra. 100 nowych postaci nie zepsuło układu, a opisy relacji są konkretne i różnorodne. Podpis źródła jest dyskretny.
- **Spells & Potions:** dobra. Nowe opisy mają różne początki i nie powtarzają skrótu ze spisu. Podpis pod wykresem jasno mówi, skąd są liczby.
- **Map of Places:** układ najmocniejszy ze wszystkich stron. Teksty są treściwe, ale mają najwięcej śladów tłumaczenia.
- **Sorting Hat:** dobra. Ekran startowy nie skacze już przy przejściu do pytania, a humor przetrwał tłumaczenie.

### Porównanie stron

- **Spójne:** nagłówek, H1 i opis pod nim, pole wyszukiwania z lupą, pigułki, wybrany wiersz, puste stany z „Clear filters”, książka filtra tomu, „Appears in books”, podpisy źródeł, przyciski, koła domów.
- **Niespójne:** kwadraty tomów łamią się w księdze, a na karcie postaci nie (uwaga 9). Tytuły filmów mają na mapie przedimek, a na półce, w książce filtra i przy Malham Cove nie mają (uwaga 1).

## Zmienione pliki

`raporty/km-ux-critic-strony-r1.md` i `raporty/zrzuty/km-ux-critic-strony-r1/`.

## Odstępstwa od specyfikacji

brak

## Prośby o zmiany w cudzych plikach

Wszystkie zmiany są opisane przy uwagach w sekcji „Otwarte problemy”.

## Rekordy „do weryfikacji”

brak (nie sprawdzałem prawdziwości faktów)

## Otwarte problemy

### 1. ważna: „in the Chamber of Secrets” brzmi jak miejsce, a nie tytuł filmu

- **Strona:** Map of Places, „In the film”. §14 p. 1.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-05-r1/z-home-gloucester.png`, `z-home-glenfinnan.png`, `map-gryffindor-1600.png`.
- **Co widać:** „Mrs Norris hangs here petrified in the Chamber of Secrets”, „In the Chamber of Secrets Harry and Ron catch up with the Hogwarts Express”, „Harry runs through the wall to Platform 9¾ in the Philosopher's Stone”.
- **Dlaczego przeszkadza:** Komnata Tajemnic to też miejsce, a Kamień to przedmiot, więc zdania znaczą co innego, niż miały. Skrócone tytuły po angielsku nie mają „the”. Malham Cove ma już poprawne „In Deathly Hallows Part 1”.
- **Zmiana:** w `data/places.json`, w polu `in_film`, usunąć „the” przed skróconym tytułem:

| id | Tytuły bez „the” |
|---|---|
| `london`, `oxford`, `durham`, `alnwick` | Philosopher's Stone, Chamber of Secrets |
| `gloucester` | Chamber of Secrets, Half-Blood Prince |
| `goathland` | Philosopher's Stone |
| `glenfinnan` | Chamber of Secrets, Prisoner of Azkaban |

- Przykład: „In Chamber of Secrets Harry and Ron catch up with the Hogwarts Express in the flying Ford. In Prisoner of Azkaban the train stops in the rain and Dementors board.”
- **Oznaczenie:** `decyzja właściciela` (teksty miejsc zatwierdza właściciel, `spec/05`).

### 2. ważna: Voldemort i Nagini mają serce i podpis „friendship”

- **Strona:** Characters, legenda, znaczki i opis pod siecią. §14 p. 1.
- **Zrzuty:** `raporty/zrzuty/km-ux-critic-strony-r1/lord-voldemort-nagini.png`, `basilisk-lord-voldemort.png`.
- **Co widać:** „Nagini · Snake · friendship”. Voldemort ma w danych 14 takich relacji, m.in. z Pettigrew, Greybackiem i Bazyliszkiem. Podobnie wyglądają Slytherin i Bazyliszek oraz Umbridge i Yaxley.
- **Dlaczego przeszkadza:** typ relacji to główna informacja tej strony, a tu przeczy zdaniu pod spodem. Do Voldemorta prowadzi jedno kliknięcie z domyślnego Harry'ego.
- **Zmiana:** w `km/components/relation_graph.py` zmienić podpis typu `friend` z „friendship” na „friend or ally”, w legendzie i w opisie. Ikona i dane bez zmian. Sprawdzić, czy legenda mieści się w jednym wierszu przy 1280 px.
- **Oznaczenie:** `decyzja właściciela` (`spec/03` nazywa ten typ „przyjaźń”).

### 3. drobna: 16 opisów relacji nadal myli osoby

- **Strona:** Characters, opis pod siecią. §14 p. 1. Pozostałość uwagi 1 z r0.
- **Zrzuty:** `raporty/zrzuty/km-ux-critic-strony-r1/fred-weasley-ron-weasley.png`, `oliver-wood-harry-potter.png`.
- **Co widać:** z Fredem w środku i kursorem na Ronie: „Ron Weasley · Gryffindor · family. The older brother who once turned little Ron's teddy bear into a spider.” Pogrubiony jest Ron, a zdanie opisuje Freda.
- **Dlaczego przeszkadza:** z jednej strony relacji zdanie opisuje inną osobę niż ta w nagłówku. `km-visual-qa-03-r1` uznał ten punkt za naprawiony, ale w pierwszych 13 opisach poniżej brakuje imienia opisywanej osoby, a w 3 ostatnich zdanie da się przeczytać na dwa sposoby.
- **Zmiana:** w `data/relations.json` wpisać:

| id | Proponowany `note` |
|---|---|
| `sirius-black--harry-potter` | Sirius is Harry's godfather, whom Harry first believed to be the man who betrayed his parents. |
| `ron-weasley--fred-weasley` | Fred once turned little Ron's teddy bear into a spider. |
| `remus-lupin--peter-pettigrew` | For years Lupin believed that his old friend Pettigrew had died a hero. |
| `harry-potter--hedwig` | Hedwig was Harry's eleventh-birthday present and his only company during summers with the Dursleys. |
| `harry-potter--oliver-wood` | Wood, Harry's first captain, wakes him at dawn to go over tactics on a board. |
| `harry-potter--quirinus-quirrell` | Quirrell, a stammering teacher, hides Harry's greatest enemy under his turban. |
| `ron-weasley--bill-weasley` | Bill, the eldest brother, takes Ron in when he leaves his friends in the forest. |
| `ron-weasley--charlie-weasley` | Ron's first wand used to belong to Charlie, his second eldest brother. |
| `bill-weasley--arthur-weasley` | Bill chose tombs and vaults over a desk at the Ministry like his father's. |
| `lee-jordan--fred-weasley` | Lee helps Fred test sweets that make your nose bleed. |
| `phineas-nigellus-black--sirius-black` | From his portrait Phineas finds fault with his great-great-grandson Sirius for as long as he can. |
| `phineas-nigellus-black--albus-dumbledore` | Phineas, a former Headmaster, grumbles but carries Albus Dumbledore's messages between his portraits. |
| `grawp--rubeus-hagrid` | Grawp is Hagrid's half-brother, brought to the Forbidden Forest in secret and on a rope. |
| `aberforth-dumbledore--albus-dumbledore` | At their sister's funeral Aberforth broke his brother's nose, and never quite forgave him. |
| `cornelius-fudge--albus-dumbledore` | Fudge once asked Albus Dumbledore for advice every day, then decided the Headmaster was after his job. |
| `fat-friar--nearly-headless-nick` | The Friar tries to persuade Nick to forgive everyone, even Peeves. |

- **Oznaczenie:** `decyzja właściciela` (zmiana danych).

### 4. drobna: kalki z polskiego na stronie Characters

- **Strona:** Characters, opisy relacji i wiersze karty. §14 p. 1.
- **Zrzut:** układ opisu jak w `raporty/zrzuty/km-ux-critic-strony-r1/fred-weasley-ron-weasley.png`; brzmienia pochodzą z danych.
- **Co widać:** „From his grandfather Voldemort has a ring” to polskie „po dziadku ma”. „Macnair wins the giants for Voldemort” brzmi, jakby wygrał olbrzymy w konkursie. „Works in the Regulation and Control of Magical Creatures” to nazwa departamentu bez słowa „Department”.
- **Dlaczego przeszkadza:** zdanie trzeba przeczytać dwa razy, a tekst zdradza tłumaczenie.
- **Zmiana:** w `data/relations.json`:

| id | Proponowany `note` |
|---|---|
| `harry-potter--james-potter` | Harry gets his untidy hair, an Invisibility Cloak and a stag-shaped Patronus from James. |
| `salazar-slytherin--lord-voldemort` | Voldemort, a distant descendant of Slytherin, inherited Parseltongue and the way into the Chamber. |
| `marvolo-gaunt--lord-voldemort` | Voldemort got a ring and his middle name from his grandfather Marvolo. |
| `james-potter--severus-snape` | It began on the train, and Snape's worst memory of James is of an afternoon by the lake. |
| `marcus-flint--draco-malfoy` | Flint gives Draco a place in the team once his father has bought everyone new brooms. |
| `walden-macnair--rubeus-hagrid` | Macnair wins the giants over to Voldemort's side, and Hagrid throws him across the hall in the last battle. |
| `severus-snape--fluffy` | Fluffy bites Snape in the leg at Hallowe'en. |
| `gilderoy-lockhart--hermione-granger` | Hermione is charmed by Lockhart and even sends him a valentine. |

- W `data/characters.json`: `filius-flitwick`, `ancestry`: „part goblin” zamiast „a goblin among the ancestors”; `amos-diggory`, `occupation`: „Ministry official dealing with magical creatures”.
- **Oznaczenie:** `decyzja właściciela` (zmiana danych).

### 5. drobna: siedem tekstów zaklęć brzmi dwuznacznie albo niezręcznie

- **Strona:** Spells & Potions, opis w księdze i skrót w spisie. §14 p. 1.
- **Zrzut:** układ jak w `raporty/zrzuty/km-visual-qa-04-r1/spells-gryffindor-1600.png`; brzmienia pochodzą z danych.
- **Co widać:** „it blew a spider up” znaczy przede wszystkim, że pająk wybuchł. „Opens the one-eyed witch” mówi o otwieraniu czarownicy. „Another layer of protection” nie ma do czego się odnieść, gdy ktoś otwiera Salvio Hexia jako pierwsze.
- **Dlaczego przeszkadza:** czytelnik źle rozumie, co robi zaklęcie.
- **Zmiana:** w `data/spells.json`:

| id | Pole | Proponowane brzmienie |
|---|---|---|
| `engorgio` | `description` | In a lesson it made a spider swell until it was bigger than a tarantula. Cast with a borrowed wand, it barely made another one shiver. |
| `dissendium` | `effect_short` | opens a secret passage |
| `confringo` | `description`, zdanie 1 | Whatever it hits bursts into flames and flies apart. |
| `salvio-hexia` | `description` | Not enough to protect a tent on its own, so Hermione cast it together with several other charms. |
| `meteolojinx-recanto` | `description` | Mr Weasley's advice for a Ministry office where it would not stop raining. |
| `legilimens` | `description`, zdanie 1 | The victim's memories flash past like scenes from a film. |
| `wingardium-leviosa` | `description`, koniec | …and at Hallowe'en a troll's club. |

- **Oznaczenie:** `decyzja właściciela` (dane zaklęć zatwierdza właściciel, `spec/04`).

### 6. drobna: cztery niezręczne zwroty na mapie

- **Strona:** Map of Places i lista miejsc na Home. §14 p. 1.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-05-r1/z-home-glenfinnan.png`, `map-gryffindor-1600.png`, `raporty/zrzuty/km-visual-qa-02-r1/home-gryffindor-1600.png`.
- **Co widać:** opis Glenfinnan zaczyna się od cyfry i nie ma czasownika: „21 arches of unreinforced concrete, 30 metres high, with trains since 1901.” Na liście tylko Oxford ma przedimek: „the grand staircase” obok „railway viaduct” i „village station”.
- **Dlaczego przeszkadza:** te zdania odstają od reszty, która jest naturalna.
- **Zmiana:** w `data/places.json`:

| id | Pole | Proponowane brzmienie |
|---|---|---|
| `glenfinnan` | `on_site`, zdanie 1 | Its 21 arches of unreinforced concrete stand 30 metres high and have carried trains since 1901. |
| `london` | `on_site`, zdanie 3 | You don't need a train ticket to take a photo with it. |
| `alnwick` | `on_site`, zdanie 2 | Only Windsor is a larger inhabited castle in England. |
| `oxford` | `role` | grand staircase |

- Cały opis Glenfinnan ma po zmianie 226 znaków (limit 240).
- **Oznaczenie:** `decyzja właściciela` (teksty miejsc zatwierdza właściciel, `spec/05`).

### 7. drobna: trzy teksty quizu tracą sens po angielsku

- **Strona:** Sorting Hat, pytania 4, 5 i 7. §14 p. 1.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-06-r1/q5-gryffindor-1600.png`, `q7-gryffindor-1600.png`, `q4-gryffindor-1600.png`.
- **Co widać:** „a letter you sent twenty years from now” łączy czas przeszły z przyszłością. Na pytanie „What is it thinking about?” trzy odpowiedzi zaczynają się od „That…”, co nie pasuje gramatycznie. „Feet up on top” to kalka.
- **Dlaczego przeszkadza:** pytanie to główny element ekranu, a przy liście z przyszłości trzeba się domyślać pomysłu.
- **Zmiana:** w `data/quiz.json`:

| id | Proponowane brzmienie |
|---|---|
| `letter`, `text` | An owl brings a letter you will write twenty years from now. It holds one sentence. |
| `hat`, `text` | The Hat has been silent for a minute now. What is on its mind? |
| `hat` / `thought` | The question you are silently asking it. |
| `mirror` / `desk` | Yourself at the Head's desk, with your feet up. |

- **Oznaczenie:** `decyzja właściciela` (`spec/06`: treść pytań zmienia się tylko za jego zgodą).

### 8. drobna: zdanie przy wybranym tomie jest niezręczne i pomija eliksiry

- **Strona:** Home z wybranym tomem, zdanie nad półką. §14 p. 1.
- **Zrzut:** `raporty/zrzuty/km-visual-qa-02-r1/filtr-1600x1000-t5.png`.
- **Co widać:** „Characters and spells now come only from the book Order of the Phoenix.” Pod spodem szuflada liczy „24 spells and potions”.
- **Dlaczego przeszkadza:** „now come only from” brzmi, jakby zmieniło się pochodzenie postaci, a nie widok. Zdanie nie mówi też, że filtr obejmuje eliksiry.
- **Zmiana:** w `views/home.py` (`shelf`, linia 196) wpisać: „Showing only characters, spells and potions from <strong>Order of the Phoenix</strong>.”
- **Oznaczenie:** `decyzja właściciela` (`spec/02` wymienia tylko postacie i zaklęcia).

### 9. drobna: siódmy kwadrat tomu spada do drugiego wiersza

- **Strona:** Spells & Potions, eliksir w księdze przy 1536 px. §14 p. 8.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-04-r1/eliksir-felix-felicis-1536x880.png`, `eliksir-polyjuice-potion-1536x880.png`; dla porównania `eliksir-polyjuice-potion-1280x880.png`.
- **Co widać:** kwadraty 1–6 stoją w rzędzie, a „7” samo pod nimi. Na karcie postaci i w księdze przy 1280 px wszystkie siedem jest w jednym rzędzie. Rząd potrzebuje 300 px, a kartka ma tu ok. 296 px.
- **Dlaczego przeszkadza:** ten sam element wygląda tu na zepsuty. 1536 px to częsta szerokość laptopa (Full HD przy skali 125%).
- **Zmiana:** w `km/ui.py` (`volume_squares`) zmniejszyć odstęp z 8 do 6 px. Rząd ma wtedy 288 px i mieści się w obu miejscach.

### Co działa dobrze i powinno zostać

1. Ton nowych opisów zaklęć i relacji: konkretne sceny zamiast definicji, z humorem (`liberacorpus`, `homorphus`, `kingsley-shacklebolt--sirius-black`).
2. Podział ról w Spells & Potions: spis mówi krótko, co zaklęcie robi, a księga opowiada, gdzie się pojawiło, bez powtórzeń.
3. Układ wszystkich stron po przejściu na angielski: regał, sieć, księga i mapa nadal są pierwszą rzeczą, na którą się patrzy.

# km-ux-critic, zadanie strony, runda r0

## Status

`gotowe z uwagami`: 9 uwag, w tym 2 ważne. Pięć ma oznaczenie `decyzja właściciela`. Żadna strona nie wygląda jak szablon.

Obejrzane: wszystkie strony w 4 motywach przy 1600 px, Gryffindor przy 1280 px oraz wybrane stany z folderów `km-visual-qa-02-r0` do `-06-r0`, także przy 1920×911. Tiara obejrzana na ekranach startu, pytań i wyniku. Aplikacji nie uruchamiałem, bo nie brakowało zrzutu. Pozostałe motywy i większość stanów oglądałem na arkuszach zbiorczych (pomniejszone zrzuty) z `raporty/zrzuty/km-ux-critic-strony-r0/`.

### Pierwsze wrażenie (przed lekturą specyfikacji stron)

| Strona | Co przyciąga wzrok | Co jest niejasne lub szablonowe |
|---|---|---|
| Strona główna | regał z tomami, potem ciemny panel mapy | co dokładnie filtruje kliknięcie grzbietu |
| Postacie | koło z inicjałami w środku sieci i ciemna karta | nic istotnego |
| Zaklęcia i eliksiry | otwarta księga | tomy raz jako I–VII, raz jako cyfry |
| Mapa miejsc | mapa ze śladami stóp, potem zdjęcie | nic istotnego |
| Tiara, start | cztery koła domów | duża pusta karta, pod nią pusta dolna część okna |
| Tiara, pytanie | tekst pytania | nic istotnego |
| Tiara, wynik | nazwa domu z ikoną | nic istotnego |

### Ocena według `spec/zasady.md` §14

| Punkt | Strona główna | Postacie | Zaklęcia | Mapa | Tiara |
|---|---|---|---|---|---|
| 1. Tekst mówi coś konkretnego | uwaga 3 | uwaga 1 | dobrze | dobrze | dobrze |
| 2. Opisy nie są z jednej formy | dobrze | dobrze | dobrze | dobrze | dobrze |
| 3. Brak elementów spoza specyfikacji, zmiana jest widoczna | dobrze | dobrze | dobrze | dobrze | uwaga 7 |
| 4. Nie widać domyślnego Streamlita | dobrze | dobrze | dobrze | dobrze | dobrze |
| 5. Ikony tylko z projektu, bez emoji | dobrze | dobrze | dobrze | dobrze | dobrze |
| 6. Jeden główny element | dobrze (regał) | dobrze (sieć) | dobrze (księga) | dobrze (mapa) | uwaga 6 (start) |
| 7. Efekty tylko ze specyfikacji | dobrze | dobrze | dobrze | dobrze | dobrze |
| 8. To samo wygląda i nazywa się tak samo | uwagi 2 i 4 | uwaga 4 | uwagi 2, 5 i 8 | uwaga 9 | dobrze |

- **Strona główna:** dobra. Regał, szuflady i probówki pokazują dane, a koperta prowadzi do quizu.
- **Postacie:** dobra. Sieć jest czytelna, a karta wygląda jak przedmiot kolekcjonerski. Zawodzą tylko opisy relacji (uwaga 1).
- **Zaklęcia i eliksiry:** dobra. Księga jest wyraźnie najważniejsza, a opisy zaklęć są konkretne i różnorodne. Prawa strona eliksirów bez składników jest prawie pusta („Brak danych”), ale to brak danych, więc nie liczę tego jako uwagi.
- **Mapa miejsc:** najmocniejsza strona. Teksty są konkretne i nie powtarzają się między „W filmie” i „Na miejscu”.
- **Tiara Przydziału:** pytania i wynik są dobre, a teksty mają własny ton. Najsłabszy jest ekran startowy (uwaga 6).

### Porównanie stron

- **Spójne:** nagłówek, H1, pigułki filtrów, wybrany wiersz listy, puste stany z „Wyczyść filtry”, przyciski główne i drugorzędne, koła domów, ciemne panele, książka filtra tomu.
- **Niespójne:** pole wyszukiwania (uwaga 4), opis pod tytułem przy filtrze tomu (5), znaczenie filtra tomu dla eliksirów (2), zapis numerów tomów (8), wielka litera w nadtytule (9).

## Zmienione pliki

`raporty/km-ux-critic-strony-r0.md` i `raporty/zrzuty/km-ux-critic-strony-r0/` (arkusze zbiorcze).

## Odstępstwa od specyfikacji

brak

## Prośby o zmiany w cudzych plikach

Wszystkie zmiany są opisane przy uwagach w sekcji „Otwarte problemy”.

## Rekordy „do weryfikacji”

brak (nie sprawdzałem prawdziwości faktów)

## Otwarte problemy

### 1. ważna: opis relacji często nie mówi, kto co zrobił

- **Strona:** Postacie, opis pod siecią po najechaniu na koło. §14 p. 1.
- **Zrzut:** `raporty/zrzuty/km-visual-qa-03-r0/stan-najechanie.png` (układ opisu). Przykłady niżej pochodzą z `data/relations.json`.
- **Co widać:** pogrubiona linia podaje osobę, na którą najechano, a zdanie pod nią zwykle nie ma podmiotu. Czytelnik przypisuje więc czynność tej osobie. Ten sam tekst pokazuje się z obu stron relacji, więc z jednej strony często wychodzi fałsz:
  - Hermiona w środku, najechanie na Hagrida: „Szuka w bibliotece argumentów, które mają uratować jego hipogryfa.” (szuka Hermiona).
  - Bellatriks w środku, najechanie na Harry'ego: „Zabiła jego ojca chrzestnego w Departamencie Tajemnic.”
  - Syriusz i Glizdogon: „Dwanaście lat siedział w Azkabanie za jego zbrodnię.” Z żadnej strony nie wiadomo, kto siedział.
- **Dlaczego przeszkadza:** to jedyne miejsce, które wyjaśnia relację.
- **Zmiana:** w `data/relations.json` wpisać imię wykonawcy w każdym `note`, w którym czynność lub zaimek pasuje do obu osób, np. „Hermiona szuka w bibliotece argumentów, które mają uratować hipogryfa Hagrida.”, „Bellatriks zabiła jego ojca chrzestnego w Departamencie Tajemnic.”. Zdania o obojgu („Poznali się…”) zostają. Test dla każdego zdania: ma być zrozumiałe po najechaniu z obu stron.
- **Oznaczenie:** `decyzja właściciela`, bo to zmiana danych. Pasuje do zaplanowanych poprawek danych na koniec projektu.

### 2. ważna: szuflada liczy eliksiry z tomu, a strona pokazuje wszystkie

- **Strona:** Strona główna i Zaklęcia z filtrem tomu. §14 p. 8.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-02-r0/filtr-1920x911-t5.png`, `raporty/zrzuty/km-visual-qa-04-r0/tom3-gryffindor-1920x911.png`.
- **Co widać:** przy tomie 5 szuflada pokazuje „18 zaklęć i eliksirów” (17 zaklęć i 1 eliksir). Po jej otwarciu szafka nadal ma 6 naczyń, bez znaku, które należą do tomu. Przy tomie 3 szuflada liczy 8, a na stronie jest 7 zaklęć i 6 eliksirów.
- **Dlaczego przeszkadza:** ten sam filtr znaczy co innego na dwóch sąsiednich ekranach, więc liczba wygląda na błędną.
- **Zmiana:** w `km/components/potion_shelf.py` i `views/spells.py` przygasić do 30% naczynia spoza wybranego tomu, tak jak filtr części filmu przygasza miejsca na mapie. Naczynia zostają klikalne.
- **Oznaczenie:** `decyzja właściciela`. `spec/02` każe liczyć eliksiry z filtrem, a `spec/04` mówi, że filtry ich nie dotyczą.

### 3. drobna: „filtrować cały dashboard” to obce słowo i nieprawda

- **Strona:** Strona główna, zdanie nad półką. §14 p. 1.
- **Zrzut:** `raporty/zrzuty/km-visual-qa-02-r0/home-gryffindor-1600.png`.
- **Co widać:** „Kliknij grzbiet, żeby filtrować cały dashboard.” Filtr działa tylko na postacie i zaklęcia, a mapa, punkty i quiz się nie zmieniają. „Dashboard” to język narzędzia, nie biblioteki.
- **Dlaczego przeszkadza:** użytkownik nie wie, czego się spodziewać po kliknięciu.
- **Zmiana:** w `views/home.py` (`shelf`) wpisać: „Im grubszy tom, tym więcej rozdziałów. Kliknij grzbiet, a zostaną postacie i zaklęcia z tego tomu.” Sprawdzić, czy mieści się w jednym wierszu przy 1280 px.
- **Oznaczenie:** `decyzja właściciela` (zdanie jest wpisane w `spec/02`).

### 4. drobna: pole wyszukiwania wygląda inaczej na dwóch stronach

- **Strona:** Postacie w porównaniu ze Stroną główną. §14 p. 8.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-03-r0/postacie-gryffindor-1600.png`, `raporty/zrzuty/km-visual-qa-02-r0/home-gryffindor-1600.png`.
- **Co widać:** na Stronie głównej pole jest pigułką z lupą, na Postaciach prostokątem bez ikony.
- **Dlaczego przeszkadza:** ta sama czynność ma dwa wyglądy, a pole bez lupy wygląda jak zwykłe pole formularza.
- **Zmiana:** w `views/characters.py` nadać polu `ch_search` zaokrąglenie 999 px i ikonę `search` po lewej, tak jak `ho_search` w `views/home.py`. Wysokość pola zostawić, bo od niej zależy wysokość listy.

### 5. drobna: opis Zaklęć nie reaguje na filtr tomu

- **Strona:** Zaklęcia i eliksiry z filtrem tomu. §14 p. 8.
- **Zrzuty:** `raporty/zrzuty/km-visual-qa-04-r0/tom3-gryffindor-1920x911.png`, `raporty/zrzuty/km-visual-qa-02-r0/postacie-z-filtrem.png`.
- **Co widać:** na Postaciach opis zmienia się na „Postacie z wybranego tomu”. Na Zaklęciach przy tej samej książce zostaje „Przewracaj strony księgi albo wybierz fiolkę z półki”.
- **Dlaczego przeszkadza:** spis skraca się z 25 do 7 pozycji i żaden tekst tego nie tłumaczy.
- **Zmiana:** w `views/spells.py` przy wybranym tomie pokazać opis „Zaklęcia z wybranego tomu”.
- **Oznaczenie:** `decyzja właściciela` (`spec/04` podaje jeden stały opis).

### 6. drobna: start quizu jest najbardziej pustym ekranem aplikacji

- **Strona:** Tiara, ekran startowy. §14 p. 6.
- **Zrzut:** `raporty/zrzuty/km-visual-qa-06-r0/tiara-gryffindor-1600.png`.
- **Co widać:** karta ma ok. 350 px wysokości, a pod nią zostaje ok. 425 px pustego tła przy oknie 1600×1000. Po „Zaczynamy” układ rośnie do 584 px.
- **Dlaczego przeszkadza:** wejście do quizu wygląda na niedokończone, a przejście do pytania zmienia wysokość układu.
- **Zmiana:** w `views/quiz.py` dać `.st-key-qu_start` od 900 px szerokości `min-height: 584px` i wyśrodkować treść w pionie. Treść i rozmiary kół bez zmian.

### 7. drobna: „Zobacz postacie z twojego domu” otwiera kartę Hermiony

- **Strona:** przejście z wyniku Tiary na Postacie. §14 p. 3.
- **Zrzut:** `raporty/zrzuty/km-visual-qa-06-r0/postacie-po-quizie.png`.
- **Co widać:** po przydziale do Slytherinu lista jest zawężona, ale sieć i karta, czyli większość ekranu, nadal pokazują Hermionę z Gryffindoru. Na liście nikt nie jest zaznaczony.
- **Dlaczego przeszkadza:** przycisk obiecuje osoby z domu użytkownika, a najbardziej widoczna jest osoba z innego domu.
- **Zmiana:** w `views/quiz.py`, przy obsłudze `qu_characters`, ustawić `character_id` na pierwszą alfabetycznie osobę z tego domu, chyba że wybrana osoba już do niego należy.
- **Oznaczenie:** `decyzja właściciela` (`spec/06` mówi tylko o filtrze, a `spec/zasady.md` §7 nie wymienia Tiary wśród stron zapisujących `character_id`).

### 8. drobna: tomy mają dwa zapisy na jednej stronie

- **Strona:** Zaklęcia i eliksiry. §14 p. 8.
- **Zrzut:** `raporty/zrzuty/km-visual-qa-04-r0/tom3-gryffindor-1920x911.png`.
- **Co widać:** książka filtra pokazuje „Tom 3”, a wykres pod nią oznacza ten sam tom jako „III”. Eliksiry i karta postaci używają cyfr 1–7.
- **Dlaczego przeszkadza:** trzeba przeliczać, żeby znaleźć wybrany tom na wykresie.
- **Zmiana:** w `km/components/spellbook.py` podpisać oś wykresu cyframi 1–7.
- **Oznaczenie:** `decyzja właściciela` (`spec/04` wymaga I–VII).

### 9. drobna: nadtytuł w panelu mapy zaczyna się małą literą

- **Strona:** Mapa miejsc, linia nad nazwą miejsca. §14 p. 8.
- **Zrzut:** `raporty/zrzuty/km-visual-qa-05-r0/mapa-gryffindor-1600.png`.
- **Co widać:** „dworzec King's Cross” nad „Londyn”. W księdze taka sama linia ma wielką literę: „Zaklęcie obronne”.
- **Dlaczego przeszkadza:** osobna linia od małej litery wygląda jak urwany tekst.
- **Zmiana:** w `views/map.py` (`place_panel`) zamienić pierwszą literę `role` na wielką przy wyświetlaniu, bez `capitalize()`, które zmniejszyłoby „King's Cross”. Dane i lista na Stronie głównej bez zmian.

### Co działa dobrze i powinno zostać

1. Regał na Stronie głównej: grubość grzbietu niesie dane, a wybrany tom otwiera się na miejscu i jako mała książka przechodzi na inne strony.
2. Sieć relacji: ikony na liniach i przygaszanie reszty po najechaniu dają czytelność bez polegania na kolorze.
3. Mapa ze śladami stóp i panel ze zdjęciem oraz ton tekstów quizu i wyników: konkretne, z humorem, bez haseł.

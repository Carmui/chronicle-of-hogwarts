# km-page-builder, zadanie 04, runda r0

## Status

`gotowe z uwagami`: strona działa i spełnia kryteria odbioru, a jej testy i testy fundamentu przechodzą. Do decyzji zostają: zatwierdzenie danych, poprawka jednego testu Strony głównej i dwie prośby o zmiany w cudzych plikach.

- **Testy na końcowym kodzie:** `tests/test_spells.py` 56 passed, testy fundamentu 203 passed.
- **`tests/test_home.py` i `tests/test_characters.py`:** 266 passed, 1 failed (`test_volume_filter_changes_numbers`, opis w prośbach). Uruchomione przed dwiema ostatnimi zmianami w stylach strony 04.
- **Konsola:** serwer na porcie 8513 bez błędów i ostrzeżeń. W przeglądarce są tylko odpowiedzi 404 wewnętrznych adresów Streamlita `/_stcore/`, pomijane tak samo w testach innych stron. Swój proces zamknąłem.
- **Zrzuty:** `raporty/zrzuty/km-page-builder-04-r0/`. Widok domyślny w 4 motywach przy 1280 i 1600 px, `scrollWidth` równy szerokości okna. Do porównania z makietą: `zaklecie-1280`, `eliksir-1280`, `zaklecie-1920`, `eliksir-1920`. Stany: `tom-*`, `pusta-*`, `zera-1280`, `riddikulus-fokus-1280`, `eliksir-fokus-1920`, `waskie-390`, `waskie-1000`.

### Kryteria odbioru

- [x] Spis, przewracanie stron i filtry dają spójny stan (testy sprawdzają razem spis, księgę, szafkę i `spell_id`).
- [x] Najdłuższa nazwa i najdłuższy opis mieszczą się przy 1280 px. Test wstawia do księgi wszystkie zaklęcia i eliksiry w pięciu rozmiarach okna.
- [x] Zaklęcie z samymi zerami nie psuje wykresu (test i zrzut `zera-1280`).
- [x] Postać z „Kto je rzuca” otwiera swoją kartę (mysz i Enter).
- [x] Kliknięcie fiolki otwiera eliksir, a wybór w spisie wraca do zaklęcia.
- [x] Przy 1280 px nie ma poziomego przewijania. Sprawdzone też 390, 700, 900, 1100 i 1279 px.
- [x] Przy 1280×880, 1600×900 i 1920×911 strona nie przewija się w pionie: domyślnie, z filtrem tomu, z najdłuższym opisem i z każdym eliksirem. Sprawdzone też 1535×880 i 1536×880.
- [x] Układ zgadza się z makietą przy 1280 i 1920 px, poza różnicami z sekcji „Odstępstwa”.

## Zmienione pliki

- `views/spells.py`
- `km/components/spellbook.py` (nowy)
- `km/components/potion_shelf.py` (nowy)
- `data/spells.json`, `data/potions.json`
- `tests/test_spells.py` (nowy)

## Dane do akceptacji

Wszystko wpisałem z pamięci, bez sprawdzania w źródłach. Kolumna „Niepewne” wskazuje miejsca, które warto sprawdzić najpierw, ale brak uwagi nie oznacza potwierdzenia w źródle.

Wartość większa od zera znaczy, że zaklęcie w danym tomie ktoś rzuca albo że działa ono na kogoś w fabule. Sama wzmianka się nie liczy. Wysokość liczb jest ilustracyjna, a kształty ruchu różdżki są wymyślone.

### Zaklęcia

| Nr | Nazwa | Kategoria | Skrót | Opis | Użycia, tomy 1–7 | Kto rzuca | Niepewne |
|---|---|---|---|---|---|---|---|
| 1 | Accio | użytkowe | przywołuje przedmioty | Wskazana rzecz leci prosto do ręki, nawet z drugiego końca zamku. Trzeba tylko wyraźnie pomyśleć, o co chodzi. | 0, 0, 0, 9, 5, 3, 7 | Harry, Hermiona, Molly, Fred, George | Fred i George (tom 5) |
| 2 | Aguamenti | użytkowe | tryska wodą | Z końca różdżki płynie czysta woda. Napełni kielich i ugasi pożar chaty, ale z magicznym ogniem sobie nie poradzi. | 0, 0, 0, 0, 0, 4, 1 | Harry, Hagrid | Hagrid jako rzucający (tom 6) |
| 3 | Alohomora | użytkowe | otwiera zamki | Zwykłe drzwi i okna puszczają od jednego stuknięcia. Zamki zabezpieczone magią pozostają zamknięte. | 3, 0, 1, 0, 2, 0, 0 | Hermiona | tom 5; zera w tomach 4, 6 i 7 |
| 4 | Avada Kedavra | niewybaczalne | zabija | Towarzyszy mu błysk zielonego światła, a na ciele nie zostaje żaden ślad. Nie ma na nie przeciwzaklęcia. | 0, 0, 0, 6, 3, 2, 8 | Voldemort, Bellatriks, Pettigrew, Snape | zero w tomie 1: rodzice Harry'ego giną od niego przed akcją, nazwa jeszcze nie pada |
| 5 | Avis | transmutacja | wyczarowuje stado ptaków | Po huku podobnym do wystrzału z różdżki wylatują małe, świergoczące ptaki. Hermiona potrafi też posłać je do ataku. | 0, 0, 0, 1, 0, 1, 0 | Ollivander, Hermiona | tom 6: Hermiona wyczarowuje ptaki, nie pamiętam, czy pada nazwa |
| 6 | Crucio | niewybaczalne | zadaje ból | Sprawia cierpienie bez jednej rany. Działa w pełni dopiero wtedy, gdy rzucający naprawdę chce krzywdzić. | 0, 0, 0, 5, 3, 3, 6 | Voldemort, Bellatriks, Draco, Harry | Draco jako rzucający (tom 6 próba, tom 7 pod przymusem) |
| 7 | Drętwota | obronne | ogłusza przeciwnika | Czerwony promień pozbawia trafionego przytomności. Na olbrzymy i smoki jeden czarodziej to za mało, dlatego kilka osób celuje w nie jednocześnie. | 0, 0, 0, 5, 8, 3, 9 | Harry, Hermiona, Ron, Neville | zero w tomie 3; Neville (tom 5) |
| 8 | Duro | transmutacja | zamienia w kamień | Miękka tkanina twardnieje i staje się skałą. Podczas bitwy o Hogwart gobelin zmienił się tak w ścianę, na którą wpadli ścigający. | 0, 0, 0, 0, 0, 0, 1 | Hermiona | nic nie zaznaczam |
| 9 | Expecto Patronum | obronne | wyczarowuje patronusa | Srebrzysty strażnik odgania dementorów i potrafi przenieść wiadomość. Przybiera postać zwierzęcia, innego u każdego czarodzieja, a przywołuje go tylko myśl o naprawdę szczęśliwej chwili. Trudny nawet dla dorosłych. | 0, 0, 9, 2, 5, 1, 7 | Harry, Hermiona, Ron, Luna, Lupin, Snape | tom 6: patronus tylko jako wiadomość |
| 10 | Expelliarmus | obronne | rozbraja przeciwnika | Wyrywa różdżkę z dłoni, a rzucone z dużą siłą potrafi też odrzucić człowieka. Harry sięga po nie tak często, że staje się jego znakiem rozpoznawczym. | 0, 4, 3, 3, 6, 2, 7 | Harry, Snape, Draco, Lupin, Hermiona, Ron | Lupin (tom 3) |
| 11 | Ferula | transmutacja | wyczarowuje bandaże i szynę | Usztywnia złamaną nogę, zanim zajmie się nią uzdrowiciel. Opatrunek pojawia się znikąd i sam się zawiązuje. | 0, 0, 1, 0, 0, 0, 0 | Lupin | zera poza tomem 3; kategoria (wyczarowywanie zaliczone do transmutacji) |
| 12 | Finite Incantatem | użytkowe | przerywa działanie zaklęć | Kończy to, co ktoś inny zaczął: uspokaja tańczące nogi i rozplątuje skutki nieudanego pojedynku. Klątw o dużej mocy nie zdejmie. | 0, 1, 0, 0, 1, 0, 2 | Snape, Lupin, Harry | tom 5 i 7: możliwa krótsza forma „Finite”; Lupin i Harry jako rzucający |
| 13 | Impedimento | obronne | zatrzymuje napastnika | Biegnący przeciwnik zwalnia albo zastyga w pół kroku. Efekt mija po chwili, więc daje czas na ucieczkę, a nie zwycięstwo. | 0, 0, 0, 3, 4, 2, 2 | Harry, James | **nazwa**: w oryginale „Impedimenta”, polską formę podaję z pamięci; tomy 6 i 7 |
| 14 | Imperio | niewybaczalne | odbiera wolę | Ofiara czuje błogą lekkość i robi, co każe jej cudzy głos. Osoba o silnym charakterze może się oprzeć. | 0, 0, 0, 5, 1, 2, 6 | Voldemort, Harry, Draco, Lucjusz | tomy 5 i 6: działa na postacie, ale rzucenia nie widać wprost; Draco i Lucjusz |
| 15 | Lumos | użytkowe | zapala światło | Koniec różdżki świeci jak latarka. Gasi go słowo „Nox”. | 0, 2, 4, 3, 3, 2, 5 | Harry, Hermiona | tom 6; zero w tomie 1 |
| 16 | Muffliato | użytkowe | chroni przed podsłuchem | Osoby w pobliżu słyszą tylko niewyraźny szum, więc można spokojnie rozmawiać na lekcji. Harry znalazł je w podręczniku Księcia Półkrwi. | 0, 0, 0, 0, 0, 4, 4 | Harry, Hermiona | nic nie zaznaczam |
| 17 | Obliviate | użytkowe | wymazuje wspomnienia | Usuwa z pamięci wybrane zdarzenia albo całe lata. Ministerstwo stosuje je wobec mugoli, którzy zobaczyli za dużo. | 0, 2, 1, 1, 1, 0, 3 | Lockhart, Hermiona, Kingsley | tomy 3 i 5: pamięć zmieniono, ale nazwa nie pada; Kingsley |
| 18 | Orchideus | transmutacja | wyczarowuje bukiet kwiatów | Kwiaty wyrastają wprost z końca różdżki. Ollivander sprawdził tak różdżkę Fleur przed Turniejem Trójmagicznym. | 0, 0, 0, 1, 0, 0, 0 | Ollivander | polska pisownia nazwy |
| 19 | Petrificus Totalus | obronne | paraliżuje całe ciało | Ręce przywierają do boków, nogi się łączą i człowiek pada sztywny jak deska. Nadal wszystko widzi i słyszy. | 2, 0, 0, 0, 2, 3, 3 | Hermiona, Harry, Draco | tomy 5 i 7; Draco (tom 6) |
| 20 | Protego | obronne | tworzy tarczę | Niewidzialna osłona zatrzymuje lżejsze uroki, a czasem odbija je w stronę napastnika. Przed Avada Kedavra nie chroni. | 0, 0, 0, 1, 4, 4, 6 | Harry, Hermiona | tom 4 (Harry dopiero się uczy) |
| 21 | Reparo | użytkowe | naprawia zepsute rzeczy | Odłamki wracają na miejsce i łączą się bez śladu. Złamana różdżka to wyjątek: zwykłe czary jej nie skleją. | 0, 0, 0, 1, 3, 0, 3 | Hermiona, Harry | tom 4; zera w tomach 2 i 6 (naprawianie bez podanej nazwy) |
| 22 | Riddikulus | obronne | ośmiesza bogina | Zmienia czyjś największy lęk w coś zabawnego. Najważniejsza jest wyobraźnia, bo bogina pokonuje dopiero śmiech. | 0, 0, 6, 1, 2, 0, 0 | Lupin, Neville, Ron, Seamus, Dean, Parvati, Harry, Molly | tom 4; Dean i Seamus jako rzucający |
| 23 | Serpensortia | transmutacja | wyczarowuje węża | Długi czarny gad wypada z różdżki i rusza na przeciwnika. W Klubie Pojedynków ujawniło, że Harry zna mowę węży. | 0, 3, 0, 0, 0, 0, 0 | Draco | nic nie zaznaczam |
| 24 | Silencio | użytkowe | ucisza | Odbiera głos ludziom i zwierzętom. Uczniowie ćwiczą je na rechoczących żabach i krukach. | 0, 0, 0, 0, 4, 0, 0 | Hermiona | zera w tomach 6 i 7 |
| 25 | Wingardium Leviosa | użytkowe | unosi przedmioty | Liczy się zwinny ruch nadgarstka i dokładna wymowa. Na lekcji unosiło piórko, a w Noc Duchów maczugę trolla. | 5, 0, 0, 0, 0, 0, 2 | Ron, Hermiona, Harry | tom 7: Ron i Harry |

### Eliksiry

| Nr | Nazwa | Działanie | Wygląd | Składniki | Tomy | Niepewne |
|---|---|---|---|---|---|---|
| E1 | Eliksir Wielosokowy | Na około godzinę zmienia wypijającego w inną osobę. Potrzebna jest cząstka tej osoby, na przykład włos. | Gęsty i ciemny jak błoto. Po dodaniu cząstki osoby zmienia kolor, u każdego na inny. | muchy siatkoskrzydłe, pijawki, ślaz, rdest ptasi, sproszkowany róg dwurożca, skórka boomslanga, cząstka osoby | 2, 4, 6, 7 | polskie nazwy składników; tomy 6 i 7 |
| E2 | Felix Felicis | Przez kilka godzin wszystko się udaje. W nadmiarze odbiera rozsądek, a na zawodach i egzaminach jest zakazany. | Barwy płynnego złota. Krople wyskakują nad powierzchnię, ale nigdy się nie rozlewają. | puste (na stronie „Brak danych”) | 6 | składniki nieznane, dlatego puste; zero w tomie 7 |
| E3 | Amortencja | Wywołuje silne zauroczenie, które nie jest prawdziwą miłością. Każdy czuje w niej zapach tego, co lubi najbardziej. | Ma perłowy połysk, a para unosi się nad nią spiralami. | puste (na stronie „Brak danych”) | 6 | kolor różowy z makiety jest umowny (w opisie: perłowy połysk); składniki puste |
| E4 | Veritaserum | Zmusza do mówienia prawdy. Wystarczą trzy krople, a ich użycie kontroluje Ministerstwo Magii. | Przejrzyste i bez zapachu, łatwo je pomylić z wodą. | puste (na stronie „Brak danych”) | 4, 5, 6 | tom 6; możliwa wzmianka w tomie 7; składniki puste |
| E5 | Wywar Tojadowy | Nie leczy wilkołaka, ale pozwala mu zachować ludzki umysł po przemianie. Trzeba go pić w tygodniu przed pełnią. | Lekko dymi w kielichu. Smakuje okropnie, a cukier odbiera mu działanie. | tojad | 3 | kolor umowny; możliwe wzmianki w tomach 5 i 6; jedyny pewny składnik wynika z nazwy |
| E6 | Wywar Żywej Śmierci | Usypia tak głęboko, że śpiący wygląda na zmarłego. | W trakcie warzenia ciemny jak sok z czarnej porzeczki, potem liliowy, a na końcu przejrzysty jak woda. | sproszkowany korzeń asfodelusa, piołun, korzeń waleriany | 1, 6 | lista składników niepełna (pominąłem fasolkę, której polskiej nazwy nie jestem pewien); kolor to etap warzenia |

## Odstępstwa od specyfikacji

1. **Odstęp między księgą a półką przy 1280–1535 px to 14 px, a nie 24 px**, tak jak na makiecie. Nad naczyniami jest jeszcze wolne miejsce, więc widoczna przerwa ma ok. 28 px.
2. **Kwadraty tomów w księdze mają wypełnienie `t`**, jak na makiecie. Na karcie postaci są jasne na ciemnym tle.
3. **Ruch różdżki skaluje się z księgą.** Kropki 4 px co 10 px to wymiar w polu 380×150, więc w dużym oknie są większe, a w małym mniejsze. Podpis „start” ma zawsze 12,5 px i staje po tej stronie, na której nie zasłania linii.
4. **Wykres przy 1920 px jest wyższy niż na makiecie**, bo wykorzystuje wolne miejsce na stronie.
5. **Gdy strony nie da się przewrócić, znika też „N z M”**, a nie tylko przyciski.
6. **Poniżej 1280 px spis stoi nad księgą**, a poniżej 900 px strony księgi są jedna pod drugą i na listwie stoją po dwa naczynia.
7. **Zaklęcie wybrane w wyszukiwarce zdejmuje filtr kategorii** z poprzedniej wizyty. Bez tego zamiast wyniku otworzyłoby się pierwsze zaklęcie z tej kategorii.
8. **Księga i szafka mają lekki cień**, jak na makiecie.

## Prośby o zmiany w cudzych plikach

1. **`tests/test_home.py`, `test_volume_filter_changes_numbers`:** test zmienia tylko dwa pierwsze zaklęcia i dwa pierwsze eliksiry, a zakładał, że reszta ma puste tomy. Po uzupełnieniu danych dostaje dla tomu 1 liczbę 5 zamiast 1. Strona główna liczy poprawnie. Poprawka: w `spells(raw)` i `potions(raw)` najpierw wyzerować `uses_by_volume` (`[0] * 7`) i `volumes` (`[]`) we wszystkich rekordach, a potem ustawić te dwa.
2. **`km/ui.py`:** wydzielić filtr tomu w kształcie książki (`volume_book`, `BOOK_SVG` i style), dziś powtórzony w `views/characters.py` i `views/spells.py`. Parametry: przedrostek klucza, numer i tytuł tomu, funkcja czyszcząca.
3. **`km/ui.py`, `volume_squares`:** dodać wariant na jasne tło. Teraz nadpisuję jego style w `spellbook.py` przez `!important`.

## Rekordy „do weryfikacji”

Wszystkie 25 zaklęć i 6 eliksirów.

## Otwarte problemy

1. **Wyszukiwarka i filtr tomu.** Przy wybranym tomie wyszukiwarka pokazuje też zaklęcia spoza niego. Po wybraniu takiego zaklęcia otworzy się pierwsze z listy, zgodnie z regułą ze specyfikacji, ale dla użytkownika wygląda to na błąd. Do decyzji: wyszukiwarka może pomijać takie zaklęcia albo zdejmować filtr tomu.
2. **Kategorie są umowne.** Schemat ma cztery, więc na przykład Drętwota i Petrificus Totalus są „obronne”, a wyczarowywanie jest w „Transmutacji”.

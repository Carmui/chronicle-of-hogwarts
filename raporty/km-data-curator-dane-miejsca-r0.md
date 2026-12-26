# km-data-curator, dane-miejsca, r0

## Status

`gotowe z uwagami`: propozycje czekają na decyzję właściciela.

Sprawdzone 9 z 9 miejsc. Dla wszystkich 9 jest proponowane `source`; żadne nie zostaje „do weryfikacji”, jeśli właściciel przyjmie teksty i `films`. Propozycji do decyzji jest 45 (po 5 na miejsce), a numery 46–54 to potwierdzenia bez zmian.

## Zmienione pliki

- `raporty/km-data-curator-dane-miejsca-r0.md`
- `raporty/km-data-curator-dane-miejsca-r0.json`
- `raporty/zrzuty/km-data-curator-dane-miejsca-r0/`: 9 zdjęć w `foto/` i skrypt `build.py`, który tworzy oba pliki i je sprawdza (poza gitem)

## Odstępstwa od specyfikacji

- Testy i strona na kopii danych są pominięte, zgodnie z poleceniem. Czy teksty mieszczą się w panelu, trzeba sprawdzić po zmianie kodu. Skrypt sprawdził tylko limity znaków, rozmiary zdjęć i zgodność JSON z raportem.
- Propozycje są pogrupowane miejscami, a nie w jednej tabeli poprawek, zgodnie z poleceniem.
- Polecenie zalecało User-Agent przeglądarkowy dla Wikimedia Commons. Pierwsze takie zapytanie serwer odrzucił (429, podejrzenie automatu, odesłanie do polityki robotów). Polityka wymaga, żeby narzędzie się przedstawiało, więc dalsze zapytania miały ogólną nazwę narzędzia, bez danych kontaktowych i nazwy projektu. Kolejnych blokad nie było.
- Podglądy zdjęć, zapisane strony plików i pomocnicze skrypty trafiły przez PowerShell do folderu tymczasowego sesji, czyli poza `raporty/`. W projekcie nic poza `raporty/` nie powstało. Po blokadzie zapisu przez hook reszta jest już w `raporty/`.

## Prośby o zmiany w cudzych plikach

- Orkiestrator: usunąć z `data/places.json` pole `fact` razem z wprowadzeniem `in_film` i `on_site` oraz skopiować przyjęte zdjęcia z folderu `foto/` do `static/places/`.

## Rekordy „do weryfikacji”

Brak, jeśli przyjęte będą teksty i `films`. Gdy właściciel odrzuci którąś z tych pozycji, trzeba usunąć jej adresy z `source`.

## Otwarte problemy

### Niepewne, do obejrzenia najpierw

- **4** (Londyn, `films`): lista może być niepełna. Jeden z przewodników wspomina scenę z Syriuszem na dawnej kładce w „późniejszych filmach” (zapewne część 5), ale nie podaje tytułu.
- **6** (Oksford, `in_film`): szczegół z Filchem podaje tylko jeden przewodnik, drugi mówi ogólnie o przyjeździe Harry'ego i Rona.
- **41** (Glenfinnan, `in_film`): „ostatni raz” zależy od listy filmów (patrz `films` tego miejsca), a sceny z części 3 i 4 opierają się na stronach fanowskich.
- **44** (Glenfinnan, `films`): Wikipedia i Countryfile piszą o czterech filmach bez tytułów, a czwartego (część 1 albo 6) żadna otwarta strona nie potwierdza wiarygodnie.

### Do rozstrzygnięcia

- **Lacock i część 6.** National Trust podaje, że ulice wioski Lacock grały w „Księciu Półkrwi” Budleigh Babberton. Punkt na mapie to opactwo, więc propozycja obejmuje tylko części 1 i 2. Jeśli „Lacock” ma znaczyć także wioskę, trzeba dopisać 6.

### Różnice między źródłami

- Lacock: Wikipedia umieszcza zwierciadło Ain Eingarp w krużgankach, a Countryfile i dwa przewodniki w kapitularzu. W tekście jest kapitularz. Wikipedia dodaje też część 6 do filmów kręconych w opactwie, National Trust nie.
- Lacock: obecny `fact` mówi o najstarszym zachowanym negatywie na pewno, a źródło „być może”. Nowy tekst to łagodzi.
- Alnwick: Wikipedia podaje rok 1307, strona zamku 1309. W tekście jest data zamku.
- Malham Cove: jeden z przewodników uważa, że namiot dodano komputerowo. Tekst mówi o obozie w fabule, nie o rekwizycie.
- Glenfinnan: jeden z przewodników dopisuje też część 1, a jedna strona umieszcza dementorów w „Czarze Ognia”. Pozostałe temu przeczą.
- Goathland: strony kolei NYMR i parku narodowego nie dały się otworzyć (403), więc źródłami są Wikipedia, biuro podróży kolejowych, Euronews i przewodniki.

### 1. Poprawki, miejscami

#### Londyn (`londyn`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 1 | `in_film` | brak pola | Ściana na peron 9¾ to ceglane łuki między peronami 4 i 5. Harry przechodzi przez nią w „Kamieniu Filozoficznym”, a w „Komnacie Tajemnic” rozbija się o nią z Ronem. Wracamy tu w drugiej części „Insygniów Śmierci”. | [1](https://en.wikipedia.org/wiki/London_King%27s_Cross_railway_station), [2](https://www.designmynight.com/london/blog/harry-potter-filming-locations-london), [3](https://www.wbstudiotour.co.uk/hogwarts-express). Ekipa przebrała łuki między peronami 4 i 5; trzy wymienione filmy podaje przewodnik, a studio Warner Bros. potwierdza pierwszy i ostatni. | potwierdzony |
| 2 | `on_site` | brak pola | Dworzec działa od 1852 roku, a półkolistą halę odjazdów dobudowano w 2012. W hali, obok sklepu, stoi wózek bagażowy do połowy wbity w ścianę. Żeby zrobić sobie z nim zdjęcie, nie trzeba biletu na pociąg. | [1](https://www.networkrail.co.uk/who-we-are/our-history/iconic-infrastructure/the-history-of-london-kings-cross-station/), [2](https://en.wikipedia.org/wiki/London_King%27s_Cross_railway_station), [3](https://www.historic-uk.com/HistoryMagazine/DestinationsUK/Harry-Potter-Platform-9-Three-Quarters/), [4](https://thirdeyetraveller.com/platform-9-3-4-london/). Zarządca dworca podaje otwarcie 14 października 1852 i nową halę z marca 2012; wózek stoi poza strefą biletową. | potwierdzony |
| 3 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/londyn.jpg), 960×639, 248 KB. Opis: „Peron 7 pod łukowym, przeszklonym dachem, po bokach stoją dwa pociągi”. Podpis: Fot. Mike Peel (www.mikepeel.net), Wikimedia Commons, CC BY-SA 4.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:King%27s_Cross_platform_7.jpg>), [licencja](https://creativecommons.org/licenses/by-sa/4.0). Peron 7, a nie sama ściana z filmu. Zdjęcie z 2009 roku, więc pociągi są dawne, a kolory mocno podbite. Bez ludzi. | potwierdzony |
| 4 | `films` | pusta lista | 1, 2, 7.2 | [1](https://www.wbstudiotour.co.uk/hogwarts-express), [2](https://www.designmynight.com/london/blog/harry-potter-filming-locations-london), [3](https://gretastravels.com/harry-potter-filming-locations-london/). Te trzy części są nazwane wprost. | **niepewny** |
| 5 | `source` | do weryfikacji | adresy z wierszy 1, 2 i 4 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/London_King%27s_Cross_railway_station) | Ma sens tylko razem z przyjętymi 1, 2 i 4 | potwierdzony |

#### Oksford (`oksford`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 6 | `in_film` | brak pola | Na szczycie tych schodów profesor McGonagall wita pierwszoroczniaków w „Kamieniu Filozoficznym”. W „Komnacie Tajemnic” na dole czeka Filch, który łapie Harry'ego i Rona po locie fordem. | [1](https://thirdeyetraveller.com/harry-potter-christ-church-oxford/), [2](https://insidersoxford.com/oxford-harry-potter/), [3](https://www.experienceoxfordshire.org/oxford-harry-potter/). Powitanie przez McGonagall potwierdzają trzy strony; scenę z Filchem na dole schodów opisuje jedna. | **niepewny** |
| 7 | `on_site` | brak pola | Schody prowadzą do jadalni kolegium Christ Church. Obecne są z 1805 roku, a wachlarzowe sklepienie nad nimi z 1638. Samej jadalni nie filmowano, ale na niej wzorowano Wielką Salę zbudowaną w studiu. | [1](https://chch.ox.ac.uk/visit/things-to-see), [2](https://thirdeyetraveller.com/harry-potter-christ-church-oxford/), [3](https://insidersoxford.com/oxford-harry-potter/). Kolegium podaje daty 1805 (schody) i 1638 (sklepienie); przewodniki wyjaśniają, że sala w filmie to studyjna dekoracja. | potwierdzony |
| 8 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/oksford.jpg), 960×640, 208 KB. Opis: „Kamienne schody z latarniami pod wachlarzowym sklepieniem”. Podpis: Fot. Jonas Magnus Lystad, Wikimedia Commons, CC0 1.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Christ_Church,_Oxford,_The_Grand_Staircase.jpg>), [licencja](https://creativecommons.org/publicdomain/zero/1.0/deed.en). Dokładnie te schody, które widać w filmie. Bez ludzi. | potwierdzony |
| 9 | `films` | pusta lista | 1, 2 | [1](https://thirdeyetraveller.com/harry-potter-christ-church-oxford/), [2](https://insidersoxford.com/oxford-harry-potter/). Obie strony wymieniają pierwsze dwie części. Oficjalna strona kolegium potwierdza schody, ale bez tytułów filmów. | potwierdzony |
| 10 | `source` | do weryfikacji | adresy z wierszy 6, 7 i 9 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Christ_Church,_Oxford) | Ma sens tylko razem z przyjętymi 6, 7 i 9 | potwierdzony |

#### Lacock (`lacock`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 11 | `in_film` | brak pola | Quirrell uczy tu obrony przed czarną magią, a Snape eliksirów. W kapitularzu Harry znajduje zwierciadło Ain Eingarp. To „Kamień Filozoficzny”, ale krużganki grają korytarze szkoły także w „Komnacie Tajemnic”. | [1](https://www.nationaltrust.org.uk/discover/film-tv/explore-harry-potter-filming-locations), [2](https://www.countryfile.com/go-outdoors/where-is-harry-potter-filmed), [3](https://thirdeyetraveller.com/lacock-harry-potter-locations/). National Trust: krużganki jako korytarze i klasy w dwóch pierwszych filmach; Countryfile i przewodnik przypisują sceny do sal. | potwierdzony |
| 12 | `on_site` | brak pola | Opactwo założyła w 1232 roku hrabina Ela z Salisbury, a z czasem stało się domem. W 1835 roku William Fox Talbot sfotografował tu okno wykuszowe. To być może najstarszy zachowany negatyw na świecie. | [1](https://en.wikipedia.org/wiki/Lacock_Abbey). Artykuł podaje rok 1232, założycielkę i negatyw z 1835 roku z zastrzeżeniem „być może”. | potwierdzony |
| 13 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/lacock.jpg), 960×640, 212 KB. Opis: „Dziedziniec z trawnikiem otoczony gotyckimi arkadami krużganków”. Podpis: Fot. Daderot, Wikimedia Commons, CC0 1.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Cloisters_-_Lacock_Abbey_-_Wiltshire,_England_-_DSC00844.jpg>), [licencja](https://creativecommons.org/publicdomain/zero/1.0/deed.en). Krużganki, które grały korytarze, widziane z dziedzińca. Bez ludzi. | potwierdzony |
| 14 | `films` | pusta lista | 1, 2 | [1](https://www.nationaltrust.org.uk/discover/film-tv/explore-harry-potter-filming-locations). Właściciel opactwa, National Trust, mówi o dwóch pierwszych filmach. | potwierdzony |
| 15 | `source` | do weryfikacji | adresy z wierszy 11, 12 i 14 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Lacock_Abbey) | Ma sens tylko razem z przyjętymi 11, 12 i 14 | potwierdzony |

#### Gloucester (`gloucester`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 16 | `in_film` | brak pola | Tędy Percy prowadzi nowych Gryfonów, a Harry i Ron kryją się przed trollem („Kamień Filozoficzny”). W „Komnacie Tajemnic” wisi tu spetryfikowana Pani Norris, w „Księciu Półkrwi” Snape rozmawia z Malfoyem. | [1](https://www.visitgloucester.co.uk/discover/blog/read/2021/11/20-years-of-movie-magic-harry-potter-and-the-philosophers-stone-scenes-filmed-in-gloucester-b119), [2](https://www.visitgloucester.co.uk/discover/blog/read/2021/11/20-years-of-movie-magic-harry-potter-and-the-chamber-of-secrets-in-gloucester-cathedral-b120), [3](https://www.visitgloucester.co.uk/discover/blog/read/2021/11/20-years-of-movie-magic-harry-potter-and-the-half-blood-prince-in-gloucester-cathedral-b126). Miejska organizacja turystyczna opisuje każdą z tych scen i podaje część krużganków. | potwierdzony |
| 17 | `on_site` | brak pola | Krużganki katedry mają jedne z najstarszych sklepień wachlarzowych w Anglii, z XIV wieku. W północnym skrzydle jest umywalnia mnichów, w południowym 20 wnęk do nauki. W samej katedrze leży król Edward II. | [1](https://gloucestercathedral.org.uk/cathedral/heritage/architecture), [2](https://en.wikipedia.org/wiki/Gloucester_Cathedral). Strona katedry opisuje umywalnię, 20 wnęk i grobowiec; o najstarszych zachowanych sklepieniach pisze Wikipedia. | potwierdzony |
| 18 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/gloucester.jpg), 960×654, 213 KB. Opis: „Narożnik krużganków z wachlarzowym sklepieniem i ciemnymi płytami w posadzce”. Podpis: Fot. Nilfanion, Wikimedia Commons, CC BY-SA 3.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Cloister,_Gloucester_Cathedral_1.jpg>), [licencja](https://creativecommons.org/licenses/by-sa/3.0). Krużganki z filmu, szeroki kąt. Ludzie tylko jako drobne sylwetki w głębi. | potwierdzony |
| 19 | `films` | pusta lista | 1, 2, 6 | [1](https://www.visitgloucester.co.uk/discover/film/productions), [2](https://en.wikipedia.org/wiki/Gloucester_Cathedral). Obie strony wymieniają części 1, 2 i 6. | potwierdzony |
| 20 | `source` | do weryfikacji | adresy z wierszy 16, 17 i 19 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Gloucester_Cathedral) | Ma sens tylko razem z przyjętymi 16, 17 i 19 | potwierdzony |

#### Malham Cove (`malham-cove`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 21 | `in_film` | brak pola | W pierwszej części „Insygniów Śmierci” Harry i Hermiona obozują na skałach nad urwiskiem, ukrywając się przed Voldemortem. Ekipa kręciła tu przez kilka dni w listopadzie 2009 roku. | [1](https://www.malhamdale.com/television-and-film-locations/), [2](https://www.malhamdale.com/Harry-Potter-Malham-Cove/), [3](https://www.countryfile.com/go-outdoors/where-is-harry-potter-filmed), [4](https://en.wikipedia.org/wiki/Malham_Cove). Lokalna strona turystyczna podaje obóz na szczycie i kilkudniowe zdjęcia w listopadzie 2009. | potwierdzony |
| 22 | `on_site` | brak pola | Ściana ma 80 metrów. Pod koniec epoki lodowcowej spadała z niej rzeka, a w grudniu 2015 roku po ulewach wodospad na krótko wrócił. Na szczyt, do spękanej wapiennej płyty, prowadzi około 400 stopni. | [1](https://en.wikipedia.org/wiki/Malham_Cove), [2](https://www.geolsoc.org.uk/GeositesMalhamCove). Wikipedia podaje wysokość, stopnie i powrót wodospadu 6 grudnia 2015; towarzystwo geologiczne potwierdza dawny wodospad i płytę. | potwierdzony |
| 23 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/malham-cove.jpg), 960×643, 287 KB. Opis: „Spękana wapienna płyta na szczycie klifu, za nią zielona dolina”. Podpis: Fot. Alethe, Wikimedia Commons, CC BY-SA 3.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Cove_pavement_view_of_Airedale.jpg>), [licencja](https://creativecommons.org/licenses/by-sa/3.0). Szczyt, na którym kręcono, a nie sama ściana. Bez ludzi. Największy plik. | potwierdzony |
| 24 | `films` | pusta lista | 7.1 | [1](https://en.wikipedia.org/wiki/Malham_Cove), [2](https://thirdeyetraveller.com/malham-cove-harry-potter-walk/). Obie strony wskazują pierwszą część „Insygniów Śmierci”. | potwierdzony |
| 25 | `source` | do weryfikacji | adresy z wierszy 21, 22 i 24 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Malham_Cove) | Ma sens tylko razem z przyjętymi 21, 22 i 24 | potwierdzony |

#### Goathland (`goathland`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 26 | `in_film` | brak pola | To Hogsmeade z „Kamienia Filozoficznego”. Hagrid odbiera stąd pierwszoroczniaków, a w finale żegna Harry'ego i daje mu album ze zdjęciami. Zamek i góry w tle dodano komputerowo. | [1](https://thirdeyetraveller.com/goathland-harry-potter-hogsmeade-station/), [2](https://strikefans.com/?p=6256). Pierwsza strona opisuje obie sceny i cyfrowe tło, druga potwierdza przyjazd i scenę z albumem. | potwierdzony |
| 27 | `on_site` | brak pola | Stację otwarto w 1865 roku, a od 1973 działa na zabytkowej linii North Yorkshire Moors Railway. W dawnym magazynie towarowym jest herbaciarnia z zachowanym dźwigiem. Kładkę przeniesiono tu z Howdon-on-Tyne w 1986. | [1](https://en.wikipedia.org/wiki/Goathland_railway_station), [2](https://www.greatrail.com/the-journey-blog/2017/july/behind-the-scenes-at-goathland-station/). Daty 1865 i 1973 są w Wikipedii; herbaciarnię, dźwig i kładkę opisuje biuro podróży kolejowych. | potwierdzony |
| 28 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/goathland.jpg), 960×640, 247 KB. Opis: „Kamienny budynek stacji z czerwonymi detalami, peron i tory”. Podpis: Fot. Bods, Wikimedia Commons, CC BY-SA 2.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Goathland_railway_station_-_34078872975.jpg>), [licencja](https://creativecommons.org/licenses/by-sa/2.0). Budynek i peron z filmu. Przy lewej krawędzi widać fragment jednej osoby. | potwierdzony |
| 29 | `films` | pusta lista | 1 | [1](https://www.greatrail.com/the-journey-blog/2017/july/behind-the-scenes-at-goathland-station/), [2](https://thirdeyetraveller.com/goathland-harry-potter-hogsmeade-station/), [3](https://www.euronews.com/2026/11/02/harry-potter-set-jetting-by-train-five-magical-rail-journeys-in-the-uk). Trzy strony mówią o pierwszym filmie, jedna wprost, że tylko o nim. | potwierdzony |
| 30 | `source` | do weryfikacji | adresy z wierszy 26, 27 i 29 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Goathland_railway_station) | Ma sens tylko razem z przyjętymi 26, 27 i 29 | potwierdzony |

#### Durham (`durham`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 31 | `in_film` | brak pola | W „Kamieniu Filozoficznym” Harry wypuszcza Hedwigę na zaśnieżonym dziedzińcu, a w „Komnacie Tajemnic” Ron wymiotuje tu ślimakami. Klasę profesor McGonagall urządzono obok, w kapitularzu. | [1](https://www.durhamcathedral.co.uk/news/durham-cathedral-marks-20-years-as-a-harry-potter-filming-location), [2](https://www.durhamcathedral.co.uk/explore/the-cathedral-building-and-grounds/the-chapter-house), [3](https://thirdeyetraveller.com/durham-cathedral-harry-potter/). Katedra potwierdza Hedwigę, klasę McGonagall i dwa pierwsze filmy; scenę ze ślimakami podają przewodnik i Countryfile. | potwierdzony |
| 32 | `on_site` | brak pola | Mnisi spacerowali tędy i uczyli się od końca XII wieku. Sama katedra, zaczęta w 1093 roku, kryje grób świętego Cuthberta i od 1986 roku jest na liście UNESCO. Za wejście do krużganków się nie płaci. | [1](https://www.durhamcathedral.co.uk/explore/the-cathedral-building-and-grounds/cloisters), [2](https://en.wikipedia.org/wiki/Durham_Cathedral). Strona katedry: krużganki z końca XII wieku, wstęp wolny (mile widziany datek); Wikipedia: 1093, 1986 i grób. | potwierdzony |
| 33 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/durham.jpg), 960×638, 198 KB. Opis: „Pusty krużganek z ostrołukowymi oknami i drewnianym stropem”. Podpis: Fot. Bahnfrend, Wikimedia Commons, CC BY-SA 4.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Durham_Cathedral,_2006_(05).jpg>), [licencja](https://creativecommons.org/licenses/by-sa/4.0). Krużganek z filmu, w głębi tabliczka „Chapter House”. Okna są prześwietlone, ale obraz jest ostry. Bez ludzi. | potwierdzony |
| 34 | `films` | pusta lista | 1, 2 | [1](https://www.durhamcathedral.co.uk/explore/the-cathedral-building-and-grounds/cloisters). Katedra wymienia oba tytuły. | potwierdzony |
| 35 | `source` | do weryfikacji | adresy z wierszy 31, 32 i 34 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Durham_Cathedral) | Ma sens tylko razem z przyjętymi 31, 32 i 34 | potwierdzony |

#### Alnwick (`alnwick`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 36 | `in_film` | brak pola | Zewnętrzny dziedziniec to miejsce pierwszej lekcji na miotłach w „Kamieniu Filozoficznym”, z pechowym lotem Neville'a. Na wewnętrznym w „Komnacie Tajemnic” rozbija się latający ford Weasleyów. | [1](https://www.alnwickcastle.com/explore/on-screen/harry-potter), [2](https://www.alnwickcastle.com/harry-potter-filming-locations). Oficjalna strona zamku przypisuje obie sceny do tych dziedzińców. | potwierdzony |
| 37 | `on_site` | brak pola | Zamek od 1309 roku należy do rodu Percych, który nadal tu mieszka. W Anglii większy zamieszkany zamek to tylko Windsor. Tam, gdzie Harry uczył się latać, zwiedzający ćwiczą dziś jazdę na miotle. | [1](https://alnwickcastle.com/blog/discover-the-percy-family), [2](https://www.alnwickcastle.com/explore/the-history/the-history-of-the-castle), [3](https://en.wikipedia.org/wiki/Alnwick_Castle), [4](https://www.alnwickcastle.com/explore/whats-here/broomstick-training). Zamek podaje 1309 rok, obecność rodziny i zajęcia na miotłach; drugie miejsce po Windsorze podaje Wikipedia. | potwierdzony |
| 38 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/alnwick.jpg), 960×636, 179 KB. Opis: „Kamienne wieże zamku nad trawnikiem”. Podpis: Fot. Ian Capper, Wikimedia Commons, CC BY-SA 2.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Keep,_Alnwick_Castle_-_geograph.org.uk_-_6298546.jpg>), [licencja](https://creativecommons.org/licenses/by-sa/2.0). Główna część zamku od strony trawnika. Ludzie tylko jako drobne sylwetki w tle. | potwierdzony |
| 39 | `films` | pusta lista | 1, 2 | [1](https://www.alnwickcastle.com/harry-potter-filming-locations). Oficjalna strona wymienia obie części. | potwierdzony |
| 40 | `source` | do weryfikacji | adresy z wierszy 36, 37 i 39 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Alnwick_Castle) | Ma sens tylko razem z przyjętymi 36, 37 i 39 | potwierdzony |

#### Glenfinnan (`glenfinnan`)

| Nr | Pole | Było | Ma być | Źródło i co mówi | Pewność |
|---|---|---|---|---|---|
| 41 | `in_film` | brak pola | W „Komnacie Tajemnic” Harry i Ron doganiają tu Ekspres Hogwart latającym fordem. W „Więźniu Azkabanu” pociąg staje w ulewie i wsiadają dementorzy, a w „Czarze Ognia” przejeżdża tędy ostatni raz. | [1](https://www.belmond.com/ideas/articles/harry-potter-glenfinnan-viaduct), [2](https://strikefans.com/?p=97774), [3](http://shotonlocation-eng.blogspot.com/2015/09/glenfinnan-viaduct-scotland.html). Scenę z fordem potwierdzają wszystkie trzy; dementorów i „Czarę Ognia” opisują dwie strony o planach filmowych. | **niepewny** |
| 42 | `on_site` | brak pola | 21 łuków z betonu bez zbrojenia, 30 metrów wysokości, pociągi od 1901 roku. Od wiosny do jesieni jeździ tędy parowóz Jacobite. Widać go z punktu widokowego, na który idzie się od centrum dla zwiedzających. | [1](https://en.wikipedia.org/wiki/Glenfinnan_Viaduct), [2](https://www.networkrail.co.uk/stories/film-the-magic-of-the-glenfinnan-viaduct/), [3](https://en.wikivoyage.org/wiki/Glenfinnan), [4](https://www.visorando.com/en/walk-glenfinnan-viaduct-viewpoint-scotland/). Liczby zgadzają się w Wikipedii i u zarządcy torów; sezon parowozu i dojście opisują przewodniki. | potwierdzony |
| 43 | zdjęcie | brak pól | [podgląd](zrzuty/km-data-curator-dane-miejsca-r0/foto/glenfinnan.jpg), 960×640, 246 KB. Opis: „Parowóz ciągnie wagony po wysokim, łukowym wiadukcie wśród jesiennych wzgórz”. Podpis: Fot. Eric Kilby, Wikimedia Commons, CC BY-SA 4.0 | [strona pliku](<https://commons.wikimedia.org/wiki/File:Glenfinnan_Viaduct_-_Jacobite_Express.jpg>), [licencja](https://creativecommons.org/licenses/by-sa/4.0). Zdjęcie wskazane przez właściciela: autor i licencja potwierdzone na stronie pliku. | potwierdzony |
| 44 | `films` | pusta lista | 2, 3, 4 | [1](https://strikefans.com/?p=97774), [2](http://shotonlocation-eng.blogspot.com/2015/09/glenfinnan-viaduct-scotland.html), [3](https://jacobitetraintours.com/glenfinnan-viaduct-guide-2026). Wszystkie trzy strony wymieniają części 2, 3 i 4. | **niepewny** |
| 45 | `source` | do weryfikacji | adresy z wierszy 41, 42 i 44 oraz [strona ze współrzędnymi](https://en.wikipedia.org/wiki/Glenfinnan_Viaduct) | Ma sens tylko razem z przyjętymi 41, 42 i 44 | potwierdzony |

### 2. Nowe rekordy

Brak, zgodnie z poleceniem.

### 3. Potwierdzone bez zmian

Role zgadzają się ze źródłami z tabel powyżej. Różnice współrzędnych są najwyżej rzędu 250 m, czyli niewidoczne na tej mapie. Te numery nie wymagają decyzji.

| Nr | Rekord | `role` | `lat`, `lon` w danych | Współrzędne w źródle | Link |
|---|---|---|---|---|---|
| 46 | Londyn | dworzec King's Cross | 51.532, -0.124 | 51.5310, -0.1233 | [Wikipedia](https://en.wikipedia.org/wiki/London_King%27s_Cross_railway_station) |
| 47 | Oksford | wielkie schody | 51.75, -1.256 | 51.7503, -1.2558 | [Wikipedia](https://en.wikipedia.org/wiki/Christ_Church,_Oxford) |
| 48 | Lacock | sale lekcyjne | 51.4147, -2.117 | 51.4147, -2.1172 | [Wikipedia](https://en.wikipedia.org/wiki/Lacock_Abbey) |
| 49 | Gloucester | szkolne korytarze | 51.8675, -2.2466 | 51.8675, -2.2467 | [Wikipedia](https://en.wikipedia.org/wiki/Gloucester_Cathedral) |
| 50 | Malham Cove | wapienny klif | 54.073, -2.158 | 54.0708, -2.1586 | [Wikipedia](https://en.wikipedia.org/wiki/Malham_Cove) |
| 51 | Goathland | stacja w wiosce | 54.4008, -0.712 | 54.4000, -0.7119 | [Wikipedia](https://en.wikipedia.org/wiki/Goathland_railway_station) |
| 52 | Durham | krużganki szkoły | 54.7734, -1.5762 | 54.7736, -1.5761 | [Wikipedia](https://en.wikipedia.org/wiki/Durham_Cathedral) |
| 53 | Alnwick | lekcje latania | 55.4156, -1.706 | 55.4158, -1.7061 | [Wikipedia](https://en.wikipedia.org/wiki/Alnwick_Castle) |
| 54 | Glenfinnan | wiadukt kolejowy | 56.8762, -5.4316 | 56.8764, -5.4319 | [Wikipedia](https://en.wikipedia.org/wiki/Glenfinnan_Viaduct) |

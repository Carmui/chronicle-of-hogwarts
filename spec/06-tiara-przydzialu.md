# 06. Tiara Przydziału

Wymaga ukończonego `01`.

## Pliki

`views/quiz.py`, `km/quiz_logic.py`, `km/components/answer_cards.py`, `data/quiz.json`, `tests/test_quiz.py`.

## Cel

Siedem pytań, potem przydział do domu i zmiana motywu całej aplikacji. To najbardziej efektowny moment projektu.

Wszystkie trzy ekrany mają H1 „Tiara Przydziału” (kolor `t`).

## Ekran 1: start

- Opis: „Siedem pytań, cztery domy i jedna Tiara, która nie lubi się mylić.” oraz „Zajmie to około dwóch minut.”
- Karta (`card`, promień 20 px) z czterema domami w rzędzie (koło 88 px w kolorze `c` z ikoną w kolorze `on_c`, jak przyciski motywu w nagłówku, pod nim nazwa domu 600, 16 px) i przyciskiem głównym „Zaczynamy”. Od 900 px szerokości karta ma co najmniej 584 px wysokości, tyle co układ pytania, a treść stoi na środku.
- Jeśli quiz jest w toku (`answers` niepuste i `done` fałszywe): przyciski „Wróć do pytania N” (główny) i „Zacznij od nowa” (drugorzędny).
- Jeśli quiz jest zakończony: od razu ekran wyniku.

## Ekran 2: pytanie

Układ (1600 px): opis pod H1 „Odpowiadaj szczerze. Tiara i tak wie swoje.”, potem dwie kolumny: karta pytania (reszta szerokości) i prawa kolumna 390 px. Od 900 px szerokości obie kolumny zaczynają się i kończą na tej samej wysokości, jednakowej dla wszystkich pytań (584 px, poniżej 1200 px 600 px, a poniżej 960 px 690 px; poniżej 1200 px tekst pytania ma 27 px, a karta padding 24 px). Wolne miejsce przejmują kafelki odpowiedzi i karta profilu.

**Karta pytania** (`card`, obramowanie `line`, promień 20 px, padding 40 px):
- „Pytanie N z 7” (600, 15 px).
- Pasek postępu: wysokość 8 px, tło `line`, wypełnienie `t` = N/7 szerokości, pełne zaokrąglenie. `role="progressbar"` z `aria-valuenow`.
- Tekst pytania: Gelasio 700, 35 px, kolor `d`.
- Cztery karty odpowiedzi w siatce 2×2 (odstęp 16 px, min. wysokość 96 px): sam tekst (16 px), do lewej, wyśrodkowany w pionie, bez ikon. Stan zwykły: tło `card`, obramowanie 1 px `line`. Wybrana: obramowanie 2 px `t`, tło `#FFF6E0`, tekst 600.
- Na dole: „Wstecz” (przycisk tekstowy, `ink2`; niewidoczny przy pytaniu 1) po lewej i przycisk główny po prawej: „Następne pytanie”, a w pytaniu 7 „Poznaj swój dom”. Przycisk główny jest nieaktywny, dopóki nie wybrano odpowiedzi.

**Prawa kolumna:**
- Karta „Twój profil do tej pory”: wykres radarowy (Plotly `scatterpolar`), osie w kolejności zegarowej od góry: Odwaga, Wiedza, Lojalność, Ambicja. Skala 0–1, 3 pierścienie siatki w kolorze `line`, wypełnienie `t` z przezroczystością 20%, linia i punkty `t`. Bez legendy i paska narzędzi. Przed pierwszą odpowiedzią: pusty radar z napisem „Odpowiedz na pierwsze pytanie”.
- Pod nią ciemna karta (gradient `d` → `dd`): H2 „Tiara się waha…” (`on_dark`), tekst „Po ostatnim pytaniu zobaczysz swój dom, opis dopasowania i nowy motyw całej strony.”, cztery koła domów 52 px, takie same jak na ekranie startowym, bez podpisów.

**Komponent kart odpowiedzi (v2):** karty to `<button role="radio">` w `role="radiogroup"`; strzałki przenoszą wybór, Enter/Spacja zatwierdza, `aria-checked` odzwierciedla stan.

## Ekran 3: wynik

- Napięcie: ok. 1,5 s z napisem „Tiara się zastanawia…” i delikatną animacją ikon domów. Przy `prefers-reduced-motion` pomijane. Pokazywane tylko raz, przy pierwszym wejściu na wynik.
- Nazwa domu (Gelasio 700, 44 px, kolor `t` nowego motywu), ikona domu 64 px, trzy zdania o dopasowaniu własnymi słowami (osobny tekst dla każdego domu, w `km/quiz_logic.py`) w trzech kolumnach z podpisami „Odruch”, „Działanie”, „Dom”; nad każdą kreska 2 px w kolorze `t`, poniżej 900 px jedna pod drugą.
- Opis pod H1 „Strona przyjęła barwy twojego domu. Inny motyw wybierzesz w nagłówku.” jest widoczny tylko wtedy, gdy motyw to dom z wyniku.
- Procent dopasowania do wszystkich czterech domów: poziome paski w kolorze `c` domu z nazwą i procentem, malejąco.
- Końcowy radar (jak wyżej), w karcie tej samej wysokości co karta wyniku.
- **Motyw zmienia się od razu** na ekranie wyniku przez `set_house()`, a nie w trakcie pytań.
- Przyciski: „Zobacz postacie z twojego domu” (ustawia `character_house_filter` i otwiera Postacie; jeśli wybrana postać jest z innego domu, `character_id` zmienia się na pierwszą alfabetycznie osobę z tego domu), „Zacznij od nowa” (czyści `quiz`, motyw zostaje).

## Logika (`km/quiz_logic.py`, bez Streamlita)

- Cecha → dom: `courage` → gryffindor, `wisdom` → ravenclaw, `loyalty` → hufflepuff, `ambition` → slytherin.
- Odpowiedź daje 2 punkty cesze `primary` i 1 punkt cesze `secondary` (jeśli jest).
- Wynik: cecha z największą sumą punktów. Przy remisie wygrywa ta z remisujących, która dostała 2 punkty (`primary`) w najpóźniejszym pytaniu. Jeśli to nie rozstrzyga: kolejność `courage`, `wisdom`, `loyalty`, `ambition`.
- Procenty: punkty domu / suma punktów × 100, zaokrąglone **metodą największych reszt**, tak żeby suma wynosiła dokładnie 100.
- Radar: punkty cechy / (2 × liczba odpowiedzi), przycięte do 1.
- Wszystko liczymy zawsze od nowa z listy odpowiedzi (`answers: {question_id: answer_id}`), nigdy przez odejmowanie.
- Funkcje: `score(questions, answers) -> dict`, `winner(questions, answers) -> str`, `percentages(scores) -> dict`, `radar(questions, answers) -> dict`.

## Dane

`quiz.json`: 7 pytań zaakceptowanych przez właściciela projektu. Treść zmienia się tylko za jego zgodą. Zasady dla pytań:
- Wymyślona sytuacja ze świata magii, która zdradza charakter nie wprost (portret, sowa, list), a nie problem do rozwiązania z pytaniem „Co robisz?”. Każde pytanie ma inny pomysł.
- Ton pół żartem, pół serio.
- Każda odpowiedź brzmi atrakcyjnie; ambicja nie oznacza bycia złym.
- Bez nazw domów. Kolejność cech w odpowiedziach różna w każdym pytaniu.
- Bez kopiowania pytań z oficjalnych ani innych quizów.

## Kryteria odbioru

- [ ] Każdy z czterech domów da się uzyskać; test odpowiada samymi odpowiedziami jednej cechy.
- [ ] Testy obejmują remis (obie reguły rozstrzygania), zmianę odpowiedzi i sumę procentów równą 100 dla wielu losowych zestawów odpowiedzi.
- [ ] Przejście na inną stronę i powrót nie kasuje odpowiedzi.
- [ ] Motyw zmienia się dopiero na ekranie wyniku.
- [ ] Cały quiz da się przejść samą klawiaturą (test Playwright).
- [ ] „Zobacz postacie z twojego domu” otwiera Postacie z aktywnym filtrem tego domu.

# km-page-builder, zadanie 06, runda r0

## Status

`gotowe z uwagami`: strona działa i testy przechodzą. Uwagi: jedna prośba o zmianę w fundamencie, kilka odstępstw i jedno kryterium sprawdzone tylko do granicy cudzej strony.

- **Testy:** pełny `pytest` → **239 passed** (203 testy fundamentu i 36 w `tests/test_quiz.py`).
- **Konsola:** serwer na porcie 8515 i przeglądarka bez błędów i ostrzeżeń. Proces zamknięty.
- **Zrzuty:** `raporty/zrzuty/km-page-builder-06-r0/`, 4 motywy × 1280 i 1600 px. `tiara-<dom>-<szerokość>.png` to ekran startowy, a `tiara-<ekran>-<dom>-<szerokość>.png` to pytania 1, 4 i 7, napięcie i wynik. Zmierzona szerokość treści równa się szerokości okna. Obejrzałem pytanie 7 i wynik we wszystkich 8 wariantach, start w 4 motywach przy 1280 px, a resztę wyrywkowo.

### Kryteria odbioru

- [x] Każdy z czterech domów da się uzyskać (`test_every_house_is_reachable`, `test_result_sets_the_house`).
- [x] Testy obejmują obie reguły remisu, zmianę odpowiedzi i sumę 100 dla 3000 losowych zestawów. Drugiej reguły remisu nie da się wywołać prawdziwymi wagami, gdy jest choć jedna odpowiedź, więc test podnosi wagę `secondary` do 3.
- [x] Przejście na inną stronę i powrót nie kasuje odpowiedzi (AppTest i przeglądarka, także „Wstecz” przeglądarki).
- [x] Motyw zmienia się dopiero na ekranie wyniku.
- [x] Cały quiz da się przejść samą klawiaturą (`test_whole_quiz_with_keyboard_only`).
- [x] „Zobacz postacie z twojego domu” otwiera `/postacie?dom=<dom>` (przeglądarka) i ustawia `character_house_filter` (AppTest). Samej listy z filtrem nie sprawdziłem, bo strona Postacie jest szkieletem.

## Zmienione pliki

- `views/quiz.py`
- `km/quiz_logic.py` (nowy)
- `km/components/answer_cards.py` (nowy)
- `data/quiz.json`: treść pytań 2–7. Wszystkie `id` z zalążka zostały, zmieniła się kolejność odpowiedzi.
- `tests/test_quiz.py` (nowy)

## Odstępstwa od specyfikacji

1. **Opis pod H1 na ekranie wyniku.** Specyfikacja go nie podaje, a `page_header()` wymaga. Jest: „Strona przyjęła barwy twojego domu. Inny motyw wybierzesz w nagłówku.”
2. **Nagłówki „Dopasowanie do domów” i „Twój profil”** na ekranie wyniku są moje, bo specyfikacja ich nie nazywa.
3. **Napięcie zasłania całe okno, także nagłówek,** i ma kolory niezależne od motywu. Inaczej nowy motyw nagłówka zdradziłby dom przed końcem animacji. Motyw zmienia się od razu, pod zasłoną. Możliwe jest krótkie mignięcie nowego nagłówka, zanim zasłona się narysuje; nie mierzyłem tego.
4. **Strzałki od razu wybierają kartę,** jak w zwykłej grupie radiowej. Enter i Spacja wybierają kartę z fokusem, ale nie przechodzą do następnego pytania.
5. **Dodatkowa funkcja `ranking()`** w `km/quiz_logic.py`: domy z procentami malejąco, ze zwycięzcą na początku także po remisie. `winner()` i `percentages()` zwracają klucze domów, a `score()` i `radar()` klucze cech.

Zachowanie, którego specyfikacja nie rozstrzyga:
- Po powrocie z innej strony widać ekran startowy z „Wróć do pytania N”.
- „Zacznij od nowa” w obu miejscach prowadzi do ekranu startowego.
- Po zmianie pytania fokus przechodzi na karty odpowiedzi.

## Prośby o zmiany w cudzych plikach

1. `km/theme.py`, `_controls_css()`: nieaktywny przycisk główny. Streamlit zabiera mu tło, a reguła `:disabled` dodaje przezroczystość 50%, więc napis jest prawie niewidoczny. Potrzebna reguła dla `{SEL_PRIMARY}:disabled` z tłem i ramką `var(--km-t)` oraz tekstem `#FFFFFF`. Obejście jest w `views/quiz.py` (`.st-key-qu_next button:disabled`) i po zmianie można je usunąć.

## Rekordy „do weryfikacji”

brak (wszystkie pytania mają `source: "opracowanie własne"`)

## Otwarte problemy

1. Pytanie 1 ma `secondary: null` we wszystkich odpowiedziach, bo tabela w specyfikacji nie podaje cech dodatkowych. W pytaniach 2–7 każda cecha jest dodatkowa tyle samo razy.
2. Po „Poznaj swój dom” fokus klawiatury nie przechodzi na nazwę domu. Tab prowadzi do przycisków wyniku, co sprawdza test klawiatury.
3. Odświeżenie strony w przeglądarce zaczyna nową sesję, więc kasuje odpowiedzi. Tak działa `st.session_state`.

# km-reviewer, zadanie 01, runda r2

## Status

`gotowe`: wszystkie uwagi z r1 są naprawione, poprawki nie wprowadziły nowych błędów i nie mam nowych uwag.

- **Zakres kontroli:** tylko zmiany z r2, zgodnie z poleceniem. Resztę kodu sprawdziłem w r0 i r1.
- **Pełny `pytest`:** `203 passed in 46.76s`, bez testów pominiętych.
- **Start aplikacji (port 8522):** konsola serwera bez błędów i ostrzeżeń, proces zamknięty. Konsola przeglądarki na 5 stronach też jest czysta (pominięte są zapytania `_stcore`).
- **Zmienione pliki:** daty plików zgadzają się z raportem budowniczego: `km/ui.py`, `km/theme.py`, `app.py`, `tests/test_app.py`. Wszystkie są w sekcji **Pliki** w `spec/01-fundament.md`. Zmiany w `spec/` i `.claude/` wprowadził orkiestrator (według polecenia).
- **Zakazy:** w plikach `.py` nie ma `set_option`, `components.v1`, odwołań do `DOCS/` ani nowych adresów zewnętrznych. `requirements*.txt` i `static/fonts/` są bez zmian.

### Uwagi z r1

| Nr | Stan | Własna próba w przeglądarce | Stały test |
|---|---|---|---|
| 1. Stare nasłuchy | naprawione | Po 20 zmianach motywu i 10 zmianach strony działa 1 obserwator. W osobnej próbie, po 6 zmianach motywu, „Wstecz” poprawia adres 1 raz. | `test_header_script_keeps_one_set_of_listeners` |
| 2. Cudze dane a testy fundamentu | naprawione | Dopisek jest w `spec/zasady.md` §12 pkt 2. | nie dotyczy |
| 3. Fokus w menu | naprawione | Po Enter fokus z obrysem zostaje na wybranym linku, także po „Wstecz”. Po kliknięciu myszą obrysu nie ma. | `test_menu_link_keeps_focus_after_enter` |
| 4. Adres ze starym domem | naprawione | Menu kliknięte 0, 10, 20, 40, 60, 100 i 200 ms po zmianie domu: adres i motyw po odświeżeniu są zawsze poprawne. | `test_address_follows_the_house_after_a_quick_menu_click` |
| 5. Opis `set_house()` | naprawione | Oba sposoby z docstringu od razu zmieniają kolor nagłówka i adres, a `st.rerun()` się nie zapętla. | brak, zmienił się tylko opis |

Przeczytałem trzy nowe testy. Sprawdzają zachowanie aplikacji w przeglądarce i mają istotne asercje.

## Zmienione pliki

Tylko ten raport i pliki pomocnicze w `raporty/zrzuty/km-reviewer-01-r2/` (poza gitem).

## Odstępstwa od specyfikacji

brak

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

Bez zmian względem raportu budowniczego.

## Otwarte problemy

Brak uwag do poprawy.

Podejrzenie z r0 przechodzi do etapu 04: format `wand_path` nie jest sprawdzany, a `dane.md` tego nie wymaga.

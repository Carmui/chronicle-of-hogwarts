# km-visual-qa, zadanie 05 (Mapa miejsc), runda r0

## Status

`gotowe`. Błędów do poprawy nie znalazłem. Sprawdzony commit: 7c0f113, port 8605, Chromium (Playwright).

Testy: `test_map`, `test_theme`, `test_data`, `test_geo`, `test_ui`, `test_app`, `test_home`: 368 przeszło, 0 nie przeszło.

Zrzuty i skrypty: `raporty/zrzuty/km-visual-qa-05-r0/`.

### Kryteria odbioru (spec/05)

| Kryterium | Wynik | Jak sprawdzone |
|---|---|---|
| Numery i ślady w kolejności `route_order` | spełnione | numery 1-9 na mapie, `test_map`; po wyjęciu Malham Cove z trasy (dane testowe) numery przeliczone na 1-8, ślady idą z Goathland do Gloucester w nowej kolejności |
| Każde miejsce ma zdjęcie, podpis z autorem i licencją oraz oba teksty | spełnione | kliknięte wszystkie 9 przy 3 rozmiarach, zdjęcie wczytane (szer. 960 px); `in_film` 177-212 znaków, `on_site` 194-213 |
| Strona nie pobiera niczego z internetu | spełnione | 0 żądań poza `localhost:8605` |
| `place_id` ze strony głównej otwiera panel | spełnione | Enter na wierszu Gloucester w mini mapie, także z błędnym `?dom=` (motyw Gryffindor) |
| 1280×880, 1600×900, 1920×911 bez przewijania, z każdym miejscem | spełnione | przewijany element: 880/880, 900/900, 911/911; `scroll_width` równy szerokości okna; także z tekstami o długości 220 i 240 znaków (zapas pod tekstem 50, 79 i 90 px) |
| Filtr działa na danych testowych i znika, gdy `films` są puste | spełnione | na danych właściwych każda pigułka (1, 2, 3, 4, 6, 7.1, 7.2) zostawia jasne dokładnie miejsca z danej części, reszta ma 30%; liczba śladów bez zmian (38); przy pustych `films` nie ma filtra ani podpisu |
| Układ zgodny z makietą przy 1280 i 1920 | spełnione | porównanie z `propozycja-05` i `propozycja-05-opis`; panel 420 i 520 px, zdjęcie 16:10 i 3:2; różnią się tylko teksty, które na makiecie są wypełniaczem |
| Etykiety nie nachodzą na siebie ani na punkty przy 1280, 1600, 1920 | spełnione | prostokąty z przeglądarki, z każdym wybranym miejscem: 0 kolizji; także 1280×1000, 1536×880, 2560×1440 |

### Pozostałe sprawdzenia

- Zrzuty w 4 motywach przy 1280 i 1600 px: świeże, wszystkie 8 obejrzane. Kolory punktów, śladów, poświaty, tytułu, pigułki i panelu idą za motywem.
- Mysz: kliknięcie punktu i etykiety. Dwa szybkie kliknięcia kończą się na drugim miejscu.
- Klawiatura w 4 motywach: Tab przez 9 punktów, pigułki i oba linki; Enter i spacja wybierają miejsce, fokus zostaje na przycisku. Obrys 2 px z odstępem 2 px w kolorze `t`, na panelu w `on_dark`.
- Powrót z Tiary i zmiana motywu w nagłówku zachowują wybrane miejsce i filtr.
- Teksty w panelu i na mapie: 12,5 / 15 / 30 / 19 / 16 px, etykiety 16 px, numery 14 px, H1 44 px. Nic poniżej 12,5 px.
- Miejsce bez zdjęcia i bez `on_site`: panel zaczyna się od `role`, bez ramki i bez nagłówka „Na miejscu”.
- Okna 390, 700, 899, 900, 1100, 1279 px: brak poziomego przewijania; poniżej 900 px panel jest pod mapą.
- `prefers-reduced-motion`: brak animacji i przejść na stronie.
- Konsola serwera: czysta. Konsola przeglądarki: tylko znane 404 Streamlita dla `/mapa/_stcore/health` i `host-config`.

## Zmienione pliki

Tylko w `raporty/`: ten raport i folder `raporty/zrzuty/km-visual-qa-05-r0/` (zrzuty, skrypty, logi, kopie danych testowych w `dane-testowe/`). Proces Streamlita na porcie 8605 zamknięty.

## Odstępstwa od specyfikacji

brak

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak (wszystkie 9 rekordów `places.json` ma źródła)

## Otwarte problemy

brak

### Uwagi poza kryteriami i rzeczy niesprawdzone (nie są błędami do poprawy)

- W oknach węższych niż 1280 px (390-1279 px) prostokąt etykiety „Lacock” zahacza o prostokąt punktu Londynu. Na zrzutach `okno-900x900.png` i `okno-390x844.png` obie rzeczy pozostają czytelne, a kryterium o kolizjach dotyczy 1280, 1600 i 1920 px.
- Puste koło (miejsce bez `route_order`) ma w CSS obrys 2,5 px, a Chromium przy skali 100% rysuje 2 px. W obecnych danych takiego miejsca nie ma.
- Nie otwierałem linków do Wikimedia Commons (sprawdzone adresy i `target="_blank"`), nie sprawdzałem zgodności autorów i licencji ze stronami plików, innych przeglądarek, powiększenia systemowego ani czytnika ekranu.

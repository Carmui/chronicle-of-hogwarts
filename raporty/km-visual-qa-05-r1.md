# km-visual-qa, zadanie 05 (Mapa miejsc), runda r1

## Status

`gotowe`. Błędów do poprawy nie znalazłem. Sprawdzony commit: 2585309, port 8514, Chromium (Playwright).

Testy: `test_map`, `test_theme`, `test_data`, `test_geo`, `test_ui`, `test_app`, `test_home`: 370 przeszło, 0 nie przeszło.

Zrzuty, skrypty i logi: `raporty/zrzuty/km-visual-qa-05-r1/`.

### Uwagi z poprzednich raportów

| Raport | Uwaga | Wynik |
|---|---|---|
| `km-visual-qa-05-r0.md` | brak otwartych problemów | bez zmian |
| `km-ux-critic-strony-r0.md` nr 9 | (jedyna dotycząca Mapy) nadtytuł w panelu od małej litery | naprawione: wszystkie 9 miejsc zaczyna się od wielkiej litery, „King's Cross station” bez zmian wielkości liter w środku |

### Kryteria odbioru (spec/05)

| Kryterium | Wynik | Jak sprawdzone |
|---|---|---|
| Numery i ślady w kolejności `route_order` | spełnione | numery 1-9 i ślady na zrzutach, ukryty opis trasy w tej kolejności, `test_map`; liczba śladów nie zmienia się przy filtrze |
| Każde miejsce ma zdjęcie, podpis z autorem i licencją oraz oba teksty | spełnione | kliknięte wszystkie 9 przy 9 rozmiarach; zdjęcia wczytane (szer. 960 px); adresy pliku i licencji oraz `alt` zgodne z `places.json`; linki `target="_blank"`; `in_film` 163-210 znaków, `on_site` 200-219 |
| Strona nie pobiera niczego z internetu | spełnione | żądania tylko do `localhost:8514` (i `blob:` z tego adresu), `test_map` |
| `place_id` ze strony głównej otwiera panel | spełnione | mini mapa: Gloucester (Enter), Goathland i Glenfinnan (mysz), w trzech motywach |
| 1280×880, 1600×900, 1920×911 bez przewijania, z każdym miejscem | spełnione | 880/880, 900/900, 911/911, `scroll_width` równy szerokości okna, także z każdą pigułką filtra; to samo przy 1280×1000, 1440×900, 1536×880, 1600×1000, 2560×1440. Przy 1366×768 strona przewija się w pionie (880/768), co `zasady.md` §6 dopuszcza |
| Filtr działa na danych testowych i znika, gdy `films` są puste | spełnione | znikanie: `test_map`. Na danych właściwych każda pigułka sprawdzona (tabela niżej) |
| Układ zgodny z makietą przy 1280 i 1920 | spełnione | porównanie z `propozycja-05` i `propozycja-05-opis`; panel 420 i 520 px, zdjęcie 16:10 i 3:2; pigułki w dwóch rzędach jak na `A-slady-1280.png` |
| Etykiety nie nachodzą na siebie ani na punkty przy 1280, 1600, 1920 | spełnione | prostokąty z przeglądarki, z każdym wybranym miejscem i każdym filtrem: 0 kolizji między etykietami, z punktami i ze śladami, żadna nie wychodzi poza mapę |

### Filtr części filmu

Jasne zostają dokładnie miejsca z danym filmem w `films`, pozostałe (punkt i etykieta) mają 30%. Trasa się nie zmienia, panel wybranego miejsca też nie.

| Pigułka | Jasne miejsca | Wynik |
|---|---|---|
| All | wszystkie 9 | zgodne |
| 1 | London, Oxford, Lacock, Gloucester, Goathland, Durham, Alnwick | zgodne |
| 2 | London, Oxford, Lacock, Gloucester, Durham, Alnwick, Glenfinnan | zgodne |
| 3 | Glenfinnan | zgodne |
| 4 | Glenfinnan | zgodne |
| 5 | London, Glenfinnan | zgodne |
| 6 | Gloucester | zgodne |
| 7.1 | Malham Cove | zgodne |
| 7.2 | London | zgodne |

Pigułki: dwa rzędy (All-5 i 6-7.2) przy wszystkich sprawdzonych szerokościach od 390 do 2560 px. Nie zachodzą na ląd, etykiety, punkty ani ślady (0 próbek na lądzie).

### Pozostałe sprawdzenia

- Zrzuty w 4 motywach przy 1280 i 1600 px: świeże, wszystkie 8 obejrzane. Tytuł, punkty, ślady, poświata, pigułka i panel idą za motywem.
- Klawiatura w 4 motywach: Tab przez 9 punktów, 10 pigułek i 2 linki; Enter i spacja wybierają miejsce i pigułkę, fokus zostaje na przycisku. Obrys 2 px z odstępem 2 px w kolorze `t`, na panelu w `on_dark`.
- Mysz: kliknięcie punktu i etykiety; dwa szybkie kliknięcia kończą się na drugim miejscu.
- Przejście na Characters i Home i z powrotem, „Wstecz”/„Dalej” oraz zmiana motywu w nagłówku zachowują miejsce i filtr.
- Tekst: H1 44 px, H2 30 px, H3 19 px, treść 16 px, nadtytuł i pigułki 15 px, numery 14 px, podpis zdjęcia 12,5 px. Nic mniejszego.
- Okna 390, 700, 899, 900, 1100, 1279 px: brak poziomego przewijania; poniżej 900 px panel jest pod mapą.
- `prefers-reduced-motion`: brak animacji i przejść na stronie.
- Konsola serwera: czysta. Konsola przeglądarki: tylko znane 404 Streamlita dla `/map/_stcore/health` i `host-config`.

## Zmienione pliki

Tylko w `raporty/`: ten raport i folder `raporty/zrzuty/km-visual-qa-05-r1/`. Proces Streamlita na porcie 8514 zamknięty.

## Odstępstwa od specyfikacji

brak

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

brak (wszystkie 9 rekordów `places.json` ma źródła)

## Otwarte problemy

brak

### Uwagi poza kryteriami i rzeczy niesprawdzone (nie są błędami do poprawy)

- `spec/05`, sekcja Dane, każe pisać `in_film` „z tytułami części”. W nowych tekstach nie wszystkie części są nazwane: London nie podaje tytułu piątego filmu („Later Sirius shows him a photo of the first Order here”), a Glenfinnan pisze „It crosses again in the next two films”. Pozostałe tytuły są. Teksty zatwierdza właściciel, więc nie liczę tego jako błędu.
- Przy 1280×880 i 1536×880 pod opisem pod tytułem leży wysepka o wielkości ok. 4×3 px (`napis-lad-1280x880.png`). Tekst pozostaje czytelny.
- W oknach węższych niż 1280 px prostokąty niektórych punktów i etykiet na południu Anglii zachodzą na siebie (np. etykieta „Lacock” i punkt Londynu, jak w r0). Kryterium o kolizjach dotyczy 1280, 1600 i 1920 px.
- Nie otwierałem linków do Wikimedia Commons i licencji, nie sprawdzałem prawdziwości tekstów ani przypisań filmów ze źródłami, innych przeglądarek, powiększenia systemowego ani czytnika ekranu.

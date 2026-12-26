# km-page-builder, zadanie 05, runda r0

## Status

`gotowe z uwagami`: strona działa, a kryteria odbioru są spełnione. Uwagi: kontrast tytułu na pergaminie jest w trzech motywach niższy niż próg z `zasady.md` §4, a fakty o miejscach czekają na akceptację.

- **Testy na końcowym kodzie:** 359 passed: `test_map.py` 85, `test_home.py` 71, fundament 203. Pełnego `pytest` nie uruchamiałem (bez testów Postaci, Zaklęć i Tiary).
- **Konsola:** serwer na porcie 8514 bez błędów i ostrzeżeń (po starcie, kliknięciu miejsca i usunięciu przystanku). Testy strony kończą się błędem, gdy przeglądarka zgłosi błąd lub ostrzeżenie poza adresami Streamlita `/_stcore/`. Mój proces jest zamknięty, aplikacja na 8501 działa.
- **Zrzuty:** `raporty/zrzuty/km-page-builder-05-r0/`. `mapa-*` to 4 motywy przy 1280 i 1600 px (`scrollWidth` równy szerokości okna). `poza-trasa-*`, `pusta-trasa-*` i `dane-testowe-filtr-*` to stany dodatkowe; ostatni pokazuje dane testowe z wymyślonymi przystankami.
- **Zrzuty obejrzane:** wszystkie 8 widoków domyślnych. Potem poprawiłem szerokość lądu w wysokich oknach i zrobiłem je od nowa; z nowych obejrzałem Slytherin 1280.

### Kryteria odbioru

- [x] Trasa domyślna: 9 przystanków, 972 km, odcinki 82, 70, 51, 245, 101, 69, 72, 282.
- [x] Usunięcie przystanku przelicza numery, ślady na mapie i sumę.
- [x] Zmiana kolejności działa i przelicza odległości, myszą i klawiaturą.
- [x] Trasa przetrwa przejście na Tiarę i powrót.
- [x] Miejsce kliknięte na stronie głównej otwiera swoją kartę.
- [x] Brak przewijania przy 1280×880, 1600×900 i 1920×911: bez miejsca, z każdym z 9 miejsc i z pustą trasą.
- [x] Filtr części filmu działa na danych testowych i znika, gdy wszystkie `films` są puste.
- [x] Układ zgadza się z makietą przy 1280×880 i 1920×911. Test sprawdza położenie punktu Londyn (różnica do 2 px), resztę porównałem wzrokowo.
- [x] Etykiety nie nachodzą na siebie ani na punkty przy 1280, 1600 i 1920 px: w obliczeniach i w pomiarze w przeglądarce, także z każdym wybranym miejscem.
- [x] CSV: BOM, UTF-8, separator `;`. Plik pobrany w przeglądarce i odczytany w teście; w samym Excelu go nie otwierałem.

## Zmienione pliki

- `views/map.py`
- `km/components/parchment_map.py` (nowy)
- `data/places.json`: `fact`, `label_side`, `label_dy`, data w `meta`
- `tests/test_map.py` (nowy)

## Odstępstwa od specyfikacji

1. **Kontrast H1 na pergaminie.** Najciemniejsze tło (`#E3D3AC`) daje: Gryffindor 4,94, Ravenclaw 4,27, Hufflepuff 3,69, Slytherin 3,57. `zasady.md` §4 wymaga 4,5. Dla tekstu tej wielkości WCAG wymaga 3, a kolory pochodzą ze specyfikacji i makiety, więc ich nie zmieniłem. Do decyzji właściciela.
2. **W wysokich oknach ląd nie wypełnia całej wysokości** (np. 1280×1000), bo tytuł zasłaniałby Hebrydy. Przy rozmiarach z makiety wypełnia.
3. **`label_dy` Lacock to 15, a na makiecie ok. 12.** Przy 12 etykieta wybranego Lacock w obliczeniach zahaczała o punkt Londynu.
4. **Pusta trasa nie ma wiersza „0 przystanków, 0 km”**, tylko zdanie ze specyfikacji.
5. **Skrypt mapy pilnuje też fokusu na liście przystanków.** Streamlit po zmianie kolejności czasem go gubił. Gdy przycisk znika, fokus dostaje drugi kierunek albo „usuń” przy następnym przystanku.
6. **Współrzędne w CSV mają kropkę dziesiętną.** Polski Excel może je potraktować jako tekst. Specyfikacja tego nie rozstrzyga.

## Prośby o zmiany w cudzych plikach

brak

## Rekordy „do weryfikacji”

Wszystkie 9 miejsc w `data/places.json`.

### Dane do akceptacji

Fakty są z mojej wiedzy, bez sprawdzenia w źródłach. Części filmu są wszędzie puste, więc filtr na razie się nie pokazuje.

| Nr | Nazwa | Rola | Fakt | Części filmu | Pewność |
|---|---|---|---|---|---|
| 1 | Londyn | dworzec King's Cross | Otwarty w 1852 roku. W hali stoi wózek bagażowy w połowie wbity w ścianę. | brak | pewne |
| 2 | Oksford | wielkie schody | Należą do kolegium Christ Church. Tutejsza jadalnia była wzorem dla Wielkiej Sali. | brak | pewne |
| 3 | Lacock | sale lekcyjne | Opactwo z XIII wieku. W 1835 roku powstał tu najstarszy zachowany negatyw. | brak | pewne |
| 4 | Gloucester | szkolne korytarze | Wachlarzowe sklepienia krużganków katedry pochodzą z XIV wieku. | brak | niepewne: budowę mogły zakończyć dopiero lata po 1400 roku |
| 5 | Malham Cove | wapienny klif | Ma około 80 metrów wysokości. Pod koniec epoki lodowcowej spadał z niego wodospad. | brak | pewne; wysokość przybliżona |
| 6 | Goathland | stacja w wiosce | Na ekranie udaje Hogsmeade. Zatrzymują się tu parowozy kolei North Yorkshire Moors. | brak | pewne |
| 7 | Durham | krużganki szkoły | Budowę katedry zaczęto w 1093 roku. Od 1986 roku jest na liście UNESCO. | brak | pewne |
| 8 | Alnwick | lekcje latania | Zamek od ponad 700 lat należy do rodu Percych, który nadal w nim mieszka. | brak | pewne |
| 9 | Glenfinnan | wiadukt kolejowy | Ma 21 betonowych łuków i 30 metrów wysokości. Pociągi jeżdżą po nim od 1901 roku. | brak | pewne; makieta podawała „kamiennych”, a wiadukt jest z betonu |

## Otwarte problemy

1. Poniżej ok. 900 px szerokości mapa jest mała i punkty Gloucester, Lacock i Oksford częściowo na siebie nachodzą. Kryteria obejmują okna od 1280 px.
2. Trasa ułożona w innej kolejności może prowadzić ślady pod etykietami. Etykiety leżą na wierzchu i mają jasną obwódkę, więc są czytelne.

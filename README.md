# Chronicle of Hogwarts

An interactive fan dashboard about the world of Harry Potter, built in Streamlit. Data sits in things you would find in a wizard's library: chapters are books on a shelf, house points are vials, relationships are a web of people and film locations are a parchment map.

**[Open the app](https://chronicle-of-hogwart.streamlit.app)**

![Home page: a bookshelf with seven volumes, drawers, house points, an envelope with the quiz and a small map](screenshots/home.png)

## What you can do

| | |
|---|---|
| ![Characters page with a relationship web and a collector's card](screenshots/characters.png) | ![Spells page with an open spellbook and a shelf of potions](screenshots/spells.png) |
| **Characters.** 172 people and creatures, 598 relationships. Click someone in the web to put them at its centre. | **Spells & Potions.** 85 spells and 6 potions. See how often each spell is named in every book and who casts it. |
| ![Map of film locations with a panel about the Glenfinnan viaduct](screenshots/map.png) | ![Sorting Hat quiz with a question, four answers and a profile chart](screenshots/sorting-hat.png) |
| **Map of Places.** 9 real film locations in Great Britain on one route, with a filter for each film. | **Sorting Hat.** Seven questions. The result changes the colours of the whole site. |

- Click a book on the home page to see only the characters, spells and potions that appear in it.
- Switch between four house themes at any time in the header.
- From a window of 1280 × 880 px upwards every page fits on the screen, and only long lists scroll.

## Run it

You need Python 3.12 or newer. The project is developed and tested on 3.15.

```shell
git clone https://github.com/Carmui/chronicle-of-hogwarts.git
cd chronicle-of-hogwarts
python -m venv .venv
```

Windows (PowerShell):

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

macOS and Linux:

```shell
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

The app opens at http://localhost:8501. All its data, fonts and images are in this repository, so a local copy loads nothing from other sites while it runs.

### Tests

The tests also open the pages in a real browser, so they need Chromium. On macOS and Linux use `.venv/bin/python`.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe -m pytest
```

## Where the data comes from

| Data | Source |
|---|---|
| Characters, books and chapters | [Harry Potter Wiki](https://harrypotter.fandom.com/). Each character card links to its page. |
| Spell mentions in each book | Skyler Johnson, [“The Spells of Harry Potter”](https://public.tableau.com/app/profile/skybjohnson/viz/TheSpellsofHarryPotter/HarryPotterSpells), Tableau Public (2016), with our corrections |
| Film locations | Several sources for each place, listed in the `source` field of [`data/places.json`](data/places.json) |
| Map outline | [Natural Earth](https://www.naturalearthdata.com/), public domain |

### What to take with a pinch of Floo powder

- **Spell counts** include every time a name appears in the text, also when someone only talks about the spell. Finite Incantatem has no counts, because the source does not list it.
- **Relationships** were chosen, rated and described for this project. They have not been checked one by one against a source.
- **Potions** and some spell descriptions and casters have not been fully checked either. These records are marked `to be verified` in the data, except for the descriptions of newer spells, which may also contain details written from memory.
- **House points, quiz questions and wand movements** are made up.

## Photos and fonts

The photos come from Wikimedia Commons and were resized for the app.

| Place | Author | Licence |
|---|---|---|
| [London](https://commons.wikimedia.org/wiki/File:King%27s_Cross_platform_7.jpg) | Mike Peel (www.mikepeel.net) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| [Oxford](https://commons.wikimedia.org/wiki/File:Christ_Church,_Oxford,_The_Grand_Staircase.jpg) | Jonas Magnus Lystad | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.en) |
| [Lacock](https://commons.wikimedia.org/wiki/File:Cloisters_-_Lacock_Abbey_-_Wiltshire,_England_-_DSC00844.jpg) | Daderot | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.en) |
| [Gloucester](https://commons.wikimedia.org/wiki/File:Cloister,_Gloucester_Cathedral_1.jpg) | Nilfanion | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| [Malham Cove](https://commons.wikimedia.org/wiki/File:Cove_pavement_view_of_Airedale.jpg) | Alethe | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| [Goathland](https://commons.wikimedia.org/wiki/File:Goathland_railway_station_-_34078872975.jpg) | Bods | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0) |
| [Durham](https://commons.wikimedia.org/wiki/File:Durham_Cathedral,_2006_%2805%29.jpg) | Bahnfrend | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| [Alnwick](https://commons.wikimedia.org/wiki/File:Keep,_Alnwick_Castle_-_geograph.org.uk_-_6298546.jpg) | Ian Capper | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0) |
| [Glenfinnan](https://commons.wikimedia.org/wiki/File:Glenfinnan_Viaduct_-_Jacobite_Express.jpg) | Eric Kilby | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |

Fonts: Gelasio and Inter, both under the [SIL Open Font License 1.1](static/fonts/). The icons were drawn for this project.

## Inside the repository

| Folder | Contents |
|---|---|
| `views/` | the five pages |
| `km/` | theme, data loading and validation, and the custom components |
| `data/` | all the data as JSON |
| `tests/` | data, logic and browser tests |
| `spec/`, `raporty/` | specifications and review reports, in Polish |
| `.claude/`, `CLAUDE.md` | instructions for the Claude Code agents that helped to build and check the app |

## Licence

The code is available under the [MIT License](LICENSE). It does not cover the photos, the fonts or data taken from other sources, which keep their own terms.

## Disclaimer

This is a non-commercial fan project. It is not affiliated with or endorsed by J.K. Rowling, her publishers or Warner Bros. Harry Potter names and related marks belong to their respective owners. The repository contains no film stills and no quotations from the books.

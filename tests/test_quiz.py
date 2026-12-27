"""Sorting Hat: logika, dane, ekrany i przejście quizu w przeglądarce."""

import json
import random
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from km.data import TRAITS
from km.quiz_logic import TRAIT_HOUSE, TRAIT_LABELS, VERDICT_LABELS, VERDICTS, percentages, radar, ranking, score, winner
from km.theme import HOUSES, SEL_HEADER, SEL_MENU, SEL_SCROLLER
from km.ui import sort_key_pl
from tools.screenshot import open_page, scroll_width, wait_ready

ROOT = Path(__file__).resolve().parents[1]
RECORDS = json.loads((ROOT / "data/quiz.json").read_text(encoding="utf-8"))["items"]
TOTAL = len(RECORDS)
PEOPLE = json.loads((ROOT / "data/characters.json").read_text(encoding="utf-8"))["items"]


def _answers(trait, questions=RECORDS):
    """Same odpowiedzi, w których `trait` jest cechą główną."""
    return {q["id"]: next(a["id"] for a in q["answers"] if a["primary"] == trait) for q in questions}


def _question(number, *answers):
    """Pytanie testowe z odpowiedziami `(primary, secondary)` o id `a0`, `a1`…"""
    return {
        "id": f"q{number}",
        "answers": [{"id": f"a{i}", "primary": p, "secondary": s} for i, (p, s) in enumerate(answers)],
    }


def _pick_first(questions):
    return {q["id"]: "a0" for q in questions}


# --- Logika -------------------------------------------------------------------


@pytest.mark.parametrize("trait", TRAITS)
def test_every_house_is_reachable(trait):
    answers = _answers(trait)
    assert winner(RECORDS, answers) == TRAIT_HOUSE[trait]
    assert score(RECORDS, answers)[trait] == 2 * TOTAL
    assert radar(RECORDS, answers)[trait] == 1


def test_score_counts_primary_and_secondary():
    questions = [_question(1, ("courage", "wisdom")), _question(2, ("loyalty", None))]
    assert score(questions, _pick_first(questions)) == {"courage": 2, "wisdom": 1, "loyalty": 2, "ambition": 0}


def test_tie_is_won_by_the_latest_primary():
    first = _question(1, ("courage", None))
    second = _question(2, ("ambition", None))
    third = _question(3, ("wisdom", "courage"))  # cecha spoza remisu nie rozstrzyga
    fourth = _question(4, ("loyalty", "ambition"))
    answers = {f"q{n}": "a0" for n in range(1, 5)}
    assert winner([first, second], answers) == "slytherin"
    assert winner([second, first], answers) == "gryffindor"
    # Odwaga i ambicja mają po 3 punkty, a później główna była ambicja.
    assert winner([first, second, third, fourth], answers) == "slytherin"


def test_tie_without_primary_uses_fixed_order(monkeypatch):
    assert winner(RECORDS, {}) == "gryffindor"  # same zera
    # Cecha tylko z `secondary` nie dogoni głównych przy wadze 1, więc regułę
    # sprawdzamy przy wadze 3: remisują wiedza i ambicja, które nie były główne.
    monkeypatch.setattr("km.quiz_logic.SECONDARY_POINTS", 3)
    questions = [_question(1, ("courage", "ambition")), _question(2, ("loyalty", "wisdom"))]
    assert winner(questions, _pick_first(questions)) == "ravenclaw"


def test_changed_answer_replaces_the_previous_one():
    answers = _answers("courage")
    before = score(RECORDS, answers)
    last = RECORDS[-1]["id"]
    changed = {**answers, last: _answers("wisdom")[last]}
    assert score(RECORDS, changed) != before
    assert score(RECORDS, {**changed, last: answers[last]}) == before


def test_unknown_answers_are_skipped():
    assert sum(score(RECORDS, {"nie-ma": "a", RECORDS[0]["id"]: "nie-ma"}).values()) == 0


def test_percentages_use_largest_remainders():
    # 5/21 = 23,81%, 6/21 = 28,57%: trzy brakujące punkty dostają większe reszty.
    scores = {"courage": 5, "wisdom": 6, "loyalty": 5, "ambition": 5}
    assert percentages(scores) == {"gryffindor": 24, "ravenclaw": 28, "hufflepuff": 24, "slytherin": 24}
    assert percentages(dict.fromkeys(TRAITS, 0)) == dict.fromkeys(TRAIT_HOUSE.values(), 0)


def test_random_answers_keep_all_rules():
    generator = random.Random(6)
    seen = set()
    for _ in range(3000):
        asked = RECORDS[: generator.randint(1, TOTAL)]
        answers = {q["id"]: generator.choice(q["answers"])["id"] for q in asked}
        house = winner(RECORDS, answers)
        rows = ranking(RECORDS, answers)
        values = [percent for _, percent in rows]
        seen.add(house)
        assert sum(percentages(score(RECORDS, answers)).values()) == 100
        assert sum(values) == 100
        assert values == sorted(values, reverse=True)
        assert rows[0][0] == house
        assert all(0 <= value <= 1 for value in radar(RECORDS, answers).values())
    assert seen == set(HOUSES)


def test_logic_does_not_import_streamlit():
    assert "import streamlit" not in (ROOT / "km/quiz_logic.py").read_text(encoding="utf-8")
    assert set(TRAIT_HOUSE) == set(TRAIT_LABELS) == set(TRAITS)
    assert set(TRAIT_HOUSE.values()) == set(VERDICTS) == set(HOUSES)
    assert len(set(VERDICTS.values())) == len(HOUSES)


# --- Dane ---------------------------------------------------------------------


def test_questions_are_finished_and_do_not_reveal_houses():
    assert TOTAL == 7
    orders = [tuple(a["primary"] for a in q["answers"]) for q in RECORDS]
    assert len(set(orders)) == TOTAL, "kolejność cech ma być różna w każdym pytaniu"
    for question in RECORDS:
        texts = [question["text"], *(a["text"] for a in question["answers"])]
        assert len(set(texts)) == 5
        assert question["source"] == "own work"
        for text in texts:
            assert "do napisania" not in text
            assert not any(house.name.lower() in text.lower() for house in HOUSES.values())


def test_secondary_traits_are_balanced():
    counts = dict.fromkeys(TRAITS, 0)
    for question in RECORDS:
        for answer in question["answers"]:
            if answer["secondary"]:
                counts[answer["secondary"]] += 1
    assert len(set(counts.values())) == 1


# --- AppTest ------------------------------------------------------------------


@pytest.fixture
def quiz_app():
    """Strona Tiary z podanym stanem quizu."""

    def start(house="gryffindor", **quiz):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15)
        at.query_params["house"] = house
        at.run()
        at.session_state["quiz"] = {"answers": {}, "step": 0, "done": False, **quiz}
        at.switch_page("views/quiz.py").run()
        assert not at.exception and not at.error
        return at

    return start


def _html(at):
    return "\n".join(element.proto.body for element in at.html)


def _keys(at):
    return {button.key for button in at.button if button.key.startswith("qu_")}


def test_start_screen(quiz_app):
    at = quiz_app()
    assert _keys(at) == {"qu_begin"}
    assert "It takes about two minutes." in _html(at)
    for house in HOUSES.values():
        assert f"<span>{house.name}</span>" in _html(at)
        assert f"background:{house.c}" in _html(at)
    at.button(key="qu_begin").click().run()
    assert f"Question 1 of {TOTAL}" in _html(at)
    for house in HOUSES.values():
        assert f"width:52px;height:52px;background:{house.c}" in _html(at)
    assert _keys(at) == {"qu_next"}  # bez „Wstecz”
    assert at.button(key="qu_next").disabled


def test_start_screen_of_a_quiz_in_progress(quiz_app):
    answers = dict(list(_answers("wisdom").items())[:3])
    at = quiz_app(answers=answers, step=3)
    assert at.button(key="qu_resume").label == "Back to question 4"
    at.button(key="qu_resume").click().run()
    assert f"Question 4 of {TOTAL}" in _html(at)
    assert at.session_state["quiz"]["answers"] == answers

    at = quiz_app(answers=answers, step=3)
    at.button(key="qu_restart").click().run()
    assert at.session_state["quiz"] == {"answers": {}, "step": 0, "done": False}
    assert _keys(at) == {"qu_begin"}


def test_leaving_the_page_keeps_answers(quiz_app):
    at = quiz_app(answers=dict(list(_answers("loyalty").items())[:2]), step=1)
    at.button(key="qu_resume").click().run()
    before = json.loads(json.dumps(at.session_state["quiz"]))
    at.switch_page("views/map.py").run()
    at.switch_page("views/quiz.py").run()
    assert at.session_state["quiz"] == before
    assert at.button(key="qu_resume").label == "Back to question 2"


def test_theme_change_does_not_leave_the_question(quiz_app):
    at = quiz_app()
    at.button(key="qu_begin").click().run()
    for key in ("ravenclaw", "slytherin"):
        at.button(key=f"km_house_{key}").click().run()
        assert f"Question 1 of {TOTAL}" in _html(at)


@pytest.mark.parametrize("trait", TRAITS)
def test_result_sets_the_house(quiz_app, trait):
    house = TRAIT_HOUSE[trait]
    other = next(key for key in HOUSES if key != house)
    at = quiz_app(other, answers=_answers(trait), step=TOTAL - 1)
    at.button(key="qu_resume").click().run()
    assert at.session_state["house"] == other
    assert at.button(key="qu_next").label == "Meet your house"
    at.button(key="qu_next").click().run()
    assert not at.exception
    assert at.session_state["house"] == house
    assert at.session_state["quiz"]["done"] is True
    assert f"<h2>{HOUSES[house].name}</h2>" in _html(at)
    for label, text in zip(VERDICT_LABELS, VERDICTS[house], strict=True):
        assert f"<dt>{label}</dt><dd>{text}</dd>" in _html(at)
    assert "The Hat is thinking…" in _html(at)
    at.run()
    assert "The Hat is thinking…" not in _html(at)  # tylko raz

    at.button(key="qu_restart").click().run()
    assert at.session_state["quiz"] == {"answers": {}, "step": 0, "done": False}
    assert at.session_state["house"] == house


def test_finished_quiz_opens_the_result(quiz_app):
    at = quiz_app("hufflepuff", answers=_answers("ambition"), step=TOTAL - 1, done=True)
    assert "<h2>Slytherin</h2>" in _html(at)
    assert at.session_state["house"] == "hufflepuff"  # powrót nie nadpisuje motywu z nagłówka
    assert "The Hat is thinking…" not in _html(at)


def test_characters_button_sets_the_filter(quiz_app):
    at = quiz_app(answers=_answers("loyalty"), step=TOTAL - 1, done=True)
    at.button(key="qu_characters").click().run()
    assert not at.exception
    assert at.session_state["character_house_filter"] == "hufflepuff"
    people = sorted((p for p in PEOPLE if p["house"] == "hufflepuff"), key=lambda p: sort_key_pl(p["name"]))
    assert at.session_state["character_id"] == people[0]["id"]


def test_characters_button_keeps_a_person_from_the_house(quiz_app):
    at = quiz_app(answers=_answers("courage"), step=TOTAL - 1, done=True)
    at.button(key="qu_characters").click().run()
    assert at.session_state["character_id"] == "harry-potter"


def test_result_does_not_claim_a_theme_that_is_not_there(quiz_app):
    at = quiz_app("slytherin", answers=_answers("ambition"), step=TOTAL - 1, done=True)
    assert "The site now wears your house colours" in _html(at)
    at.button(key="km_house_hufflepuff").click().run()
    assert "The site now wears your house colours" not in _html(at) and "<h2>Slytherin</h2>" in _html(at)


# --- Przeglądarka -------------------------------------------------------------


@pytest.fixture
def open_quiz(browser, app_url):
    """Otwiera Tiarę w osobnej sesji. Błędy konsoli przerywają test na końcu."""
    contexts, messages = [], []

    def opener(house="gryffindor", width=1280, **options):
        context = browser.new_context(viewport={"width": width, "height": 1000}, **options)
        contexts.append(context)
        page = context.new_page()
        page.on("console", lambda m: messages.append(m.text)
                if m.type in ("error", "warning") and "/_stcore/" not in m.location["url"] else None)  # fmt: skip
        page.on("pageerror", lambda error: messages.append(str(error)))
        open_page(page, app_url, "sorting-hat", house)
        return page

    yield opener
    for context in contexts:
        context.close()
    assert messages == []


def _begin(page):
    page.get_by_role("button", name="Begin").click()
    _wait_question(page, 1)


def _wait_question(page, number):
    page.get_by_text(f"Question {number} of {TOTAL}", exact=True).wait_for()
    page.get_by_role("radiogroup", name=RECORDS[number - 1]["text"]).wait_for()
    wait_ready(page)


def _card(page, number, trait):
    answer = next(a for a in RECORDS[number - 1]["answers"] if a["primary"] == trait)
    return page.get_by_role("radio", name=answer["text"], exact=True)


def _next(page):
    return page.locator(".st-key-qu_next button")


def _choose(page, number, trait):
    _card(page, number, trait).click()
    page.locator(".st-key-qu_next button:enabled").wait_for()


def _finish(page, trait):
    for number in range(1, TOTAL + 1):
        _wait_question(page, number)
        _choose(page, number, trait)
        _next(page).click()


def _header_color(page):
    return page.locator(SEL_HEADER).evaluate("e => getComputedStyle(e).backgroundColor")


def _rgb(color):
    return "rgb({}, {}, {})".format(*(int(color[i : i + 2], 16) for i in (1, 3, 5)))


def _press_until(page, key, condition, limit=30):
    """Naciska klawisz, aż element z fokusem spełni warunek (`e => …`), także w shadow DOM."""
    script = f"() => {{ let e = document.activeElement; while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement; return ({condition})(e); }}"
    for _ in range(limit):
        if page.evaluate(script):
            return
        page.keyboard.press(key)
    raise AssertionError(f"{key} nie doprowadził do: {condition}")


def test_whole_quiz_with_keyboard_only(open_quiz):
    page = open_quiz("gryffindor")
    _press_until(page, "Tab", "e => e.textContent === 'Begin'")
    page.keyboard.press("Enter")
    for number in range(1, TOTAL + 1):
        _wait_question(page, number)
        # Fokus sam przechodzi na pierwszą kartę nowego pytania i widać go.
        page.wait_for_function(
            "() => { let e = document.activeElement; while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement;"
            " return e?.role === 'radio' && e.matches(':focus-visible') && getComputedStyle(e).outlineWidth === '2px'; }"
        )
        assert page.locator('[role="radio"][aria-checked="true"]').count() == 0
        assert _next(page).is_disabled()
        texts = [a["text"] for a in RECORDS[number - 1]["answers"]]
        target = next(i for i, a in enumerate(RECORDS[number - 1]["answers"]) if a["primary"] == "wisdom")
        if target == 0:
            page.keyboard.press("Space" if number % 2 else "Enter")
        for step in range(target):
            page.keyboard.press("ArrowRight" if step % 2 else "ArrowDown")
        page.locator(f'[role="radio"][aria-checked="true"][aria-label="{texts[target]}"]').wait_for()
        page.locator(".st-key-qu_next button:enabled").wait_for()
        assert _header_color(page) == _rgb(HOUSES["gryffindor"].dd)
        _press_until(page, "Tab", "e => Boolean(e.closest('.st-key-qu_next'))")
        page.keyboard.press("Enter")
    page.get_by_role("heading", name="Ravenclaw", exact=True).wait_for()
    assert _header_color(page) == _rgb(HOUSES["ravenclaw"].dd)
    page.wait_for_timeout(1600)
    _press_until(page, "Tab", "e => e.textContent === 'See characters from your house'")
    page.keyboard.press("Enter")
    page.wait_for_url("**/characters?house=ravenclaw")


def test_arrows_wrap_and_move_the_choice(open_quiz):
    page = open_quiz()
    _begin(page)
    cards = page.get_by_role("radio")
    cards.first.focus()
    for key, index in (("ArrowLeft", 3), ("ArrowRight", 0), ("ArrowDown", 1), ("ArrowUp", 0)):
        page.keyboard.press(key)
        wait_ready(page)
        assert [c.get_attribute("aria-checked") for c in cards.all()] == [str(i == index).lower() for i in range(4)]
        assert [c.get_attribute("tabindex") for c in cards.all()] == ["0" if i == index else "-1" for i in range(4)]
        assert cards.nth(index).evaluate("e => e === e.getRootNode().activeElement")


def test_card_styles_follow_the_specification(open_quiz):
    page = open_quiz("ravenclaw", width=1600)
    _begin(page)
    _choose(page, 1, "wisdom")
    page.mouse.move(0, 0)
    wait_ready(page)
    style = """e => { const s = getComputedStyle(e);
      return [s.backgroundColor, s.borderTopWidth, s.borderTopColor, s.fontWeight]; }"""
    house = HOUSES["ravenclaw"]
    assert _card(page, 1, "wisdom").evaluate(style) == [_rgb("#FFF6E0"), "2px", _rgb(house.t), "600"]
    assert _card(page, 1, "courage").evaluate(style)[:3] == [_rgb("#FFFDF7"), "1px", _rgb("#E8DEC6")]
    question = page.locator(".st-key-qu_question")
    title = question.locator("h2").evaluate(
        "e => { const s = getComputedStyle(e); return [s.fontSize, s.color, s.fontFamily.split(',')[0]]; }"
    )
    assert title == ["35px", _rgb(house.d), "Gelasio"]
    boxes = [card.bounding_box() for card in page.get_by_role("radio").all()]
    assert min(box["height"] for box in boxes) >= 96
    assert boxes[1]["x"] - (boxes[0]["x"] + boxes[0]["width"]) == pytest.approx(16, abs=0.5)
    # Karty stoją równo z paskiem postępu.
    bar = page.get_by_role("progressbar")
    assert boxes[0]["x"] == pytest.approx(bar.bounding_box()["x"], abs=0.5)
    assert boxes[1]["x"] + boxes[1]["width"] == pytest.approx(bar.bounding_box()["x"] + bar.bounding_box()["width"], abs=0.5)
    assert bar.get_attribute("aria-valuenow") == "1"
    assert page.locator(".st-key-qu_side").bounding_box()["width"] == 390


def test_back_restores_and_changes_the_answer(open_quiz):
    page = open_quiz()
    _begin(page)
    page.locator(".st-key-qu_radar").get_by_text("first question").wait_for()
    _choose(page, 1, "courage")
    page.locator(".st-key-qu_radar").get_by_text("first question").wait_for(state="detached")
    _next(page).click()
    _wait_question(page, 2)
    page.get_by_role("button", name="Back").click()
    _wait_question(page, 1)
    assert _card(page, 1, "courage").get_attribute("aria-checked") == "true"
    assert page.get_by_role("button", name="Back").count() == 0
    _choose(page, 1, "ambition")
    page.locator('.st-key-qu_radar [aria-label*="Courage 0%"][aria-label*="Ambition 100%"]').wait_for()


def test_radar_labels_are_not_clipped(open_quiz):
    page = open_quiz()
    _begin(page)
    outside = """(chart) => { const box = chart.querySelector('svg.main-svg').getBoundingClientRect();
      return [...chart.querySelectorAll('.angularaxistick text')].map((e) => [e.textContent, e.getBoundingClientRect()])
        .map(([name, r]) => [name, r.left >= box.left && r.right <= box.right]); }"""
    page.locator(".st-key-qu_radar .angularaxistick text").nth(3).wait_for()
    assert page.locator(".st-key-qu_radar").evaluate(outside) == [[label, True] for label in TRAIT_LABELS.values()]


def test_leaving_and_returning_in_browser(open_quiz):
    page = open_quiz()
    _begin(page)
    _choose(page, 1, "loyalty")
    _next(page).click()
    _wait_question(page, 2)
    page.locator(SEL_MENU).get_by_role("link", name="Map of Places").click()
    page.wait_for_url("**/map*")
    page.get_by_role("heading", name="London").wait_for()
    wait_ready(page)  # nagłówek przerysowuje się po zmianie adresu
    page.locator(SEL_MENU).get_by_role("link", name="Sorting Hat").click()
    page.get_by_role("button", name="Back to question 2").click()
    _wait_question(page, 2)
    page.get_by_role("button", name="Back").click()
    _wait_question(page, 1)
    assert _card(page, 1, "loyalty").get_attribute("aria-checked") == "true"


def test_theme_changes_only_on_the_result(open_quiz):
    page = open_quiz("hufflepuff")
    _begin(page)
    before = _rgb(HOUSES["hufflepuff"].dd)
    for number in range(1, TOTAL + 1):
        _wait_question(page, number)
        _choose(page, number, "ambition")
        assert _header_color(page) == before
        assert "house=hufflepuff" in page.url
        _next(page).click()
    curtain = page.locator(".qu-suspense")
    curtain.wait_for()  # zasłona jest widoczna
    assert not page.get_by_role("button", name="Start again").is_visible()
    curtain.wait_for(state="hidden", timeout=4_000)
    page.wait_for_url("**/sorting-hat?house=slytherin")
    assert _header_color(page) == _rgb(HOUSES["slytherin"].dd)
    name = page.get_by_role("heading", name="Slytherin", exact=True)
    assert name.evaluate("e => [getComputedStyle(e).fontSize, getComputedStyle(e).color]") == [
        "44px",
        _rgb(HOUSES["slytherin"].t),
    ]
    page.get_by_role("button", name="See characters from your house").click()
    page.wait_for_url("**/characters?house=slytherin")
    wait_ready(page)  # nagłówek przerysowuje się po zmianie adresu
    page.locator(SEL_MENU).get_by_role("link", name="Sorting Hat").click()
    name.wait_for()
    assert curtain.count() == 0  # napięcie tylko przy pierwszym wejściu
    page.get_by_role("button", name="Start again").click()
    page.get_by_role("button", name="Begin").wait_for()
    assert _header_color(page) == _rgb(HOUSES["slytherin"].dd)


def test_reduced_motion_skips_the_suspense(open_quiz):
    page = open_quiz(reduced_motion="reduce")
    _begin(page)
    _finish(page, "courage")
    page.locator(".qu-suspense").wait_for(state="attached")
    assert not page.locator(".qu-suspense").is_visible()
    assert page.get_by_role("button", name="Start again").is_visible()


@pytest.mark.parametrize("size", ((1280, 880), (1920, 911)))
def test_columns_are_level_and_page_does_not_scroll(open_quiz, size):
    """Obie kolumny mają stałą, wspólną wysokość na każdym pytaniu, a na wyniku kończą się równo."""
    page = open_quiz(width=size[0])
    page.set_viewport_size({"width": size[0], "height": size[1]})
    fits = "s => { const e = document.querySelector(s); return e.scrollHeight <= e.clientHeight; }"

    def edges(name):
        box = page.locator(f".st-key-qu_{name}").bounding_box()
        return round(box["y"]), round(box["y"] + box["height"])

    _begin(page)
    seen = set()
    for number in range(1, len(RECORDS) + 1):
        page.get_by_text(f"Question {number} of {len(RECORDS)}", exact=True).wait_for()
        wait_ready(page)
        assert edges("question") == edges("side")
        seen.add(edges("question"))
        assert page.evaluate(fits, SEL_SCROLLER)
        # Kafelki wypełniają kartę: nad przyciskiem zostaje tylko zwykły odstęp.
        cards = [card.bounding_box() for card in page.get_by_role("radio").all()]
        button = page.locator(".st-key-qu_next button").bounding_box()
        assert button["y"] - max(card["y"] + card["height"] for card in cards) == pytest.approx(24, abs=2)
        # Po kliknięciu kursor zostaje nad przyciskiem, który znów jest nieaktywny, ale ma być czytelny.
        page.locator(".st-key-qu_next").hover()
        page.wait_for_timeout(200)
        color = page.locator(".st-key-qu_next button:disabled").evaluate("e => getComputedStyle(e).backgroundColor")
        assert color == _rgb(HOUSES["gryffindor"].t)
        page.get_by_role("radio").first.click()
        page.locator(".st-key-qu_next button:enabled").click()
    assert len(seen) == 1
    page.locator(".st-key-qu_verdict").wait_for()
    page.locator(".qu-suspense").wait_for(state="hidden", timeout=5_000)
    wait_ready(page)
    assert edges("verdict") == edges("side") == edges("profile")
    assert page.evaluate(fits, SEL_SCROLLER)


def test_question_height_is_constant_in_narrower_windows(open_quiz):
    """Wysokość nie zależy od pytania ani od pogrubienia wybranej odpowiedzi."""
    heights = {900: 690, 959: 690, 960: 600, 1024: 600, 1199: 600, 1200: 584}
    page = open_quiz(width=1280)
    assert page.locator(".st-key-qu_start").bounding_box()["height"] == 584
    _begin(page)
    for number in range(1, TOTAL + 1):
        page.get_by_text(f"Question {number} of {TOTAL}", exact=True).wait_for()
        for card in range(4):
            page.get_by_role("radio").nth(card).click()
            page.get_by_role("radio", checked=True).wait_for()
            wait_ready(page)
            for width, height in heights.items():
                page.set_viewport_size({"width": width, "height": 1000})
                box = page.locator(".st-key-qu_question").bounding_box()
                assert box["height"] == pytest.approx(height, abs=1), (number, card, width)
        page.locator(".st-key-qu_next button:enabled").click()


@pytest.mark.parametrize("width", (700, 900, 1280, 1600))
def test_screens_fit_the_window(open_quiz, width):
    page = open_quiz(width=width)
    assert scroll_width(page) <= width
    _begin(page)
    assert scroll_width(page) <= width
    question, side = (page.locator(f".st-key-qu_{name}").bounding_box() for name in ("question", "side"))
    if width < 900:
        assert side["y"] >= question["y"] + question["height"]
    else:
        assert side["y"] == question["y"] and side["x"] >= question["x"] + question["width"]
    _finish(page, "wisdom")
    page.locator(".qu-suspense").wait_for(state="hidden", timeout=5_000)
    wait_ready(page)
    assert scroll_width(page) <= width
    widths = page.locator(".qu-bars .qu-track > div").evaluate_all("all => all.map((e) => e.style.width)")
    assert len(widths) == len(HOUSES)
    values = [int(re.fullmatch(r"(\d+)%", value)[1]) for value in widths]
    assert values == sorted(values, reverse=True) and sum(values) == 100

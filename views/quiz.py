"""Tiara Przydziału: start, siedem pytań i wynik.

Stan quizu jest w `st.session_state["quiz"]`, a `step` to numer pytania liczony od zera.
"""

from html import escape

import plotly.graph_objects as go
import streamlit as st

from km.components.answer_cards import answer_cards
from km.data import load_characters, load_quiz
from km.quiz_logic import TRAIT_LABELS, VERDICT_LABELS, VERDICTS, radar, ranking, winner
from km.theme import COMMON, HOUSES, House, get_house, set_house
from km.ui import icon, page_header, sort_key_pl

TITLE = "Sorting Hat"
SUSPENSE_S = 1.5

CSS = """
.st-key-qu_start, .st-key-qu_question, .st-key-qu_profile, .st-key-qu_verdict {
  background: var(--km-card); border: 1px solid var(--km-line); border-radius: 20px;
}
.st-key-qu_start { align-items: center; gap: 36px; padding: 72px 40px; margin-top: 16px; }
.qu-crests { display: flex; flex-wrap: wrap; justify-content: center; gap: 48px; }
.qu-houses { display: flex; flex-wrap: wrap; justify-content: center; gap: 24px 48px; }
.qu-houses > div { display: flex; flex-direction: column; align-items: center; gap: 12px; min-width: 96px; font-size: 16px; font-weight: 600; }
.qu-badge { display: flex; align-items: center; justify-content: center; border-radius: 50%; }
.st-key-qu_start_buttons { justify-content: center; }

.st-key-qu_layout { gap: 24px; flex-wrap: nowrap; align-items: stretch; margin-top: 16px; }
.st-key-qu_question { padding: 40px; gap: 24px; }
.st-key-qu_verdict { padding: 32px 40px; gap: 18px; }
.qu-count { margin: 0 0 12px; font-size: 15px; font-weight: 600; }
.qu-track { height: 8px; border-radius: 999px; background: var(--km-line); overflow: hidden; }
.qu-track > div { height: 100%; border-radius: 999px; }
.st-key-qu_question h2.qu-text { margin-top: 28px; font-size: 35px; line-height: 1.25; color: var(--km-d); text-wrap: balance; }
.st-key-qu_nav { justify-content: space-between; }
.st-key-qu_nav > :last-child { margin-left: auto; }
.st-key-qu_back button { padding-left: 0; padding-right: 0; }
/* Streamlit odbiera nieaktywnemu przyciskowi tło, także pod kursorem, a sam napis jest wtedy nieczytelny. */
.st-key-qu_next button:is(:disabled, :disabled:hover) { background: var(--km-t); border-color: var(--km-t); color: #FFFFFF; }

.st-key-qu_side { gap: 24px; }
.st-key-qu_profile { padding: 24px; gap: 8px; }
.st-key-qu_wait { padding: 28px 24px; border-radius: 20px; background: linear-gradient(var(--km-d), var(--km-dd)); }
.st-key-qu_wait h2 { color: var(--km-on-dark); }
.st-key-qu_wait p { margin: 10px 0 20px; font-size: 15px; line-height: 1.5; color: var(--km-on-dark); }
.qu-badges { display: flex; gap: 12px; }

/* Puste miejsce na zasłonę nie może zostawiać odstępu nad tytułem. */
:has(> .st-key-qu_curtain) { position: absolute; }
.qu-house { display: flex; align-items: center; gap: 20px; }
.st-key-qu_verdict .qu-house h2 { font-size: 44px; }
.st-key-qu_verdict dl.qu-verdict { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px 32px; margin: 24px 0 0; padding: 0; }
.qu-verdict > div { padding-top: 12px; border-top: 2px solid var(--km-t); }
.qu-verdict dt { margin: 0 0 6px; font-size: 15px; font-weight: 600; color: var(--km-t); }
.qu-verdict dd { margin: 0; font-size: 16px; line-height: 1.5; }
.st-key-qu_verdict h3 { margin: 4px 0 16px; }
.st-key-qu_verdict ul.qu-bars { list-style: none; margin: 0; padding: 0; display: grid; gap: 14px; }
.st-key-qu_verdict .qu-bars li { margin: 0; padding: 0; font-size: 15px; }
.qu-bars li > div:first-child { display: flex; justify-content: space-between; margin-bottom: 6px; }
.qu-bars strong { font-weight: 600; }

/* Obie kolumny kończą się równo, a wysokość mieści najdłuższe pytanie, więc strona nie skacze.
   Wolne miejsce biorą kafelki odpowiedzi i karta profilu. */
@media (min-width: 900px) {
  .st-key-qu_layout, .st-key-qu_start { min-height: 584px; }
  .st-key-qu_start { justify-content: center; }
  .st-key-qu_question > .st-key-qu_cards { flex: 1 0 auto; }
  .st-key-qu_cards div { height: 100%; }
  .st-key-qu_side > :has(> .st-key-qu_profile) { flex: 1 0 auto; }
  .st-key-qu_profile > .st-key-qu_radar { margin: auto 0; }
  .st-key-qu_verdict > :last-child { margin-top: auto; }
}
/* Węższa karta łamie teksty, więc pismo jest mniejsze, a wspólna wysokość większa. */
@media (min-width: 900px) and (max-width: 1199.98px) {
  .st-key-qu_layout { min-height: 600px; }
  .st-key-qu_question { padding: 24px; }
  .st-key-qu_question h2.qu-text { margin-top: 20px; font-size: 27px; }
}
@media (min-width: 900px) and (max-width: 959.98px) {
  .st-key-qu_layout { min-height: 690px; }
}
@media (max-width: 899.98px) {
  .st-key-qu_layout { flex-direction: column; }
  .st-key-qu_layout > *, .st-key-qu_side { width: 100% !important; flex: none; }
  .st-key-qu_question, .st-key-qu_verdict { padding: 24px; }
  .st-key-qu_question h2.qu-text { font-size: 27px; }
  .st-key-qu_verdict dl.qu-verdict { grid-template-columns: 1fr; }
}
"""

# Zasłona jest domyślnie ukryta, a widać ją tylko w trakcie animacji. Dzięki temu
# przy `prefers-reduced-motion`, gdy animacje są wyłączone, wynik widać od razu.
# Zakrywa też nagłówek, a jej kolory są wspólne, żeby nowy motyw nie zdradził domu.
SUSPENSE_CSS = f"""
.qu-suspense {{
  position: fixed; inset: 0; z-index: 1000; visibility: hidden; background: var(--km-bg);
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 32px;
  animation: qu-show {SUSPENSE_S}s;
}}
.qu-suspense p {{ margin: 0; font: 700 27px Gelasio, serif; color: var(--km-ink); }}
.qu-suspense .qu-crests > span {{ animation: qu-sway {SUSPENSE_S / 2}s ease-in-out infinite alternate; }}
.qu-suspense .qu-crests > span:nth-child(even) {{ animation-direction: alternate-reverse; }}
.st-key-qu_layout {{ animation: qu-hide {SUSPENSE_S}s; }}
@keyframes qu-show {{ from, to {{ visibility: visible; }} }}
@keyframes qu-hide {{ from, to {{ visibility: hidden; }} }}
@keyframes qu-sway {{ from {{ opacity: .25; }} to {{ opacity: 1; }} }}
"""


# --- Zmiany stanu (callbacki) -------------------------------------------------


def restart() -> None:
    st.session_state["quiz"] = {"answers": {}, "step": 0, "done": False}


def open_questions() -> None:
    st.session_state["qu_open"] = True


def save_answer(question_id: str, answer_id: str) -> None:
    st.session_state["quiz"]["answers"][question_id] = answer_id


def move(step: int) -> None:
    st.session_state["quiz"]["step"] = step


def finish(questions: list[dict]) -> None:
    quiz = st.session_state["quiz"]
    quiz["done"] = True
    st.session_state["qu_suspense"] = True
    set_house(winner(questions, quiz["answers"]))


def open_house(house: str) -> None:
    """Zawęża Postacie do domu. Otwarta osoba z innego domu ustępuje pierwszej z listy."""
    st.session_state["character_house_filter"] = house
    people = sorted((p for p in load_characters()[0] if p["house"] == house), key=lambda p: sort_key_pl(p["name"]))
    if people and st.session_state["character_id"] not in {person["id"] for person in people}:
        st.session_state["character_id"] = people[0]["id"]


# --- Elementy -----------------------------------------------------------------


def crests(size: int, color: str) -> str:
    return "".join(icon(house.icon, size, color) for house in HOUSES.values())


def house_badge(house: House, size: int) -> str:
    """Koło domu w tych samych kolorach i proporcjach co przycisk motywu w nagłówku."""
    return (
        f'<span class="qu-badge" style="width:{size}px;height:{size}px;background:{house.c}">'
        f"{icon(house.icon, round(size * 26 / 38), house.on_c)}</span>"
    )


def radar_figure(values: dict[str, float], answered: bool, height: int) -> go.Figure:
    """Radar cech. Plotly nie zna zmiennych CSS, więc dostaje kolory z tokenów."""
    main = get_house().t
    red, green, blue = (int(main[i : i + 2], 16) for i in (1, 3, 5))
    figure = go.Figure()
    # Pusty radar też potrzebuje śladu, bo bez niego Plotly nie rysuje osi.
    points = [*values, next(iter(values))]  # powrót do pierwszej osi zamyka kształt
    figure.add_scatterpolar(
        r=[values[trait] if answered else None for trait in points],
        theta=[TRAIT_LABELS[trait] for trait in points],
        mode="lines+markers",
        fill="toself" if answered else "none",
        fillcolor=f"rgba({red},{green},{blue},0.2)",
        line={"color": main, "width": 2},
        marker={"color": main, "size": 8},
        cliponaxis=False,
    )
    if not answered:
        figure.add_annotation(
            text="Answer the<br>first question", x=0.5, y=0.5, xref="paper", yref="paper",
            showarrow=False, bgcolor=COMMON["card"], borderpad=6,
            font={"family": "Inter, sans-serif", "size": 15, "color": COMMON["ink2"]},
        )  # fmt: skip
    line = COMMON["line"]
    figure.update_layout(
        height=height,
        margin={"l": 72, "r": 72, "t": 32, "b": 32},
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "size": 15, "color": COMMON["ink"]},
        polar={
            "bgcolor": "rgba(0,0,0,0)",
            "radialaxis": {
                "range": [0, 1], "tickvals": [1 / 3, 2 / 3, 1], "showticklabels": False,
                "showline": False, "ticks": "", "gridcolor": line,
            },
            "angularaxis": {
                "direction": "clockwise", "rotation": 90, "gridcolor": line, "linecolor": line,
                # Niewidoczne kreski odsuwają nazwy osi od punktów na krawędzi.
                "ticks": "outside", "ticklen": 8, "tickcolor": COMMON["card"], "layer": "below traces",
                "categoryorder": "array", "categoryarray": [TRAIT_LABELS[trait] for trait in values],
            },
        },
    )  # fmt: skip
    return figure


def profile_card(title: str, questions: list[dict], answers: dict[str, str], height: int) -> None:
    values = radar(questions, answers)
    if answers:
        summary = ", ".join(f"{TRAIT_LABELS[trait]} {value:.0%}" for trait, value in values.items())
    else:
        summary = "No answers yet"
    with st.container(key="qu_profile"):
        st.html(f'<h2>{escape(title)}</h2>')
        st.plotly_chart(
            radar_figure(values, bool(answers), height),
            key="qu_radar",
            theme=None,
            alt=summary,
            config={"displayModeBar": False, "staticPlot": True},
        )


# --- Ekrany -------------------------------------------------------------------


def start_screen(quiz: dict) -> None:
    page_header(
        TITLE,
        "Seven questions, four houses and one Hat that hates being wrong. It takes about two minutes.",
    )
    with st.container(key="qu_start"):
        badges = "".join(f"<div>{house_badge(house, 88)}<span>{house.name}</span></div>" for house in HOUSES.values())
        st.html(f'<div class="qu-houses">{badges}</div>', width="content")
        with st.container(key="qu_start_buttons", horizontal=True):
            if quiz["answers"]:
                st.button(
                    f"Back to question {quiz['step'] + 1}", key="qu_resume", type="primary", on_click=open_questions
                )
                st.button("Start again", key="qu_restart", on_click=restart)
            else:
                st.button("Begin", key="qu_begin", type="primary", on_click=open_questions)


def question_screen(questions: list[dict], quiz: dict) -> None:
    page_header(TITLE, "Answer honestly. The Hat knows anyway.")
    step, total = quiz["step"], len(questions)
    question = questions[step]
    selected = quiz["answers"].get(question["id"])
    with st.container(key="qu_layout", horizontal=True):
        with st.container(key="qu_question"):
            st.html(
                f'<p class="qu-count">Question {step + 1} of {total}</p>'
                f'<div class="qu-track" role="progressbar" aria-label="Quiz progress" aria-valuemin="0"'
                f' aria-valuemax="{total}" aria-valuenow="{step + 1}">'
                f'<div style="width:{(step + 1) / total:.4%};background:var(--km-t)"></div></div>'
                f'<h2 class="qu-text">{escape(question["text"])}</h2>'
            )
            answer_cards(question, selected, key="qu_cards", on_pick=save_answer)
            with st.container(key="qu_nav", horizontal=True):
                if step > 0:
                    st.button("Back", key="qu_back", type="tertiary", on_click=move, args=(step - 1,))
                last = step == total - 1
                st.button(
                    "Meet your house" if last else "Next question",
                    key="qu_next",
                    type="primary",
                    disabled=selected is None,
                    on_click=finish if last else move,
                    args=(questions,) if last else (step + 1,),
                )
        with st.container(key="qu_side", width=390):
            profile_card("Your profile so far", questions, quiz["answers"], height=260)
            with st.container(key="qu_wait"):
                badges = "".join(house_badge(house, 52) for house in HOUSES.values())
                st.html(
                    "<h2>The Hat is undecided…</h2>"
                    "<p>After the last question you will see your house and a new theme for the whole site.</p>"
                    f'<div class="qu-badges">{badges}</div>'
                )


def result_screen(questions: list[dict], quiz: dict) -> None:
    # Stałe miejsce na zasłonę, żeby jej zniknięcie nie przesuwało reszty strony.
    with st.container(key="qu_curtain"):
        if st.session_state.get("qu_suspense"):
            st.html(
                f"<style>{SUSPENSE_CSS}</style>"
                f'<div class="qu-suspense" role="status"><div class="qu-crests">{crests(72, "var(--km-ink2)")}</div>'
                "<p>The Hat is thinking…</p></div>"
            )
            st.session_state["qu_suspense"] = False

    house = HOUSES[winner(questions, quiz["answers"])]
    themed = get_house().key == house.key
    page_header(TITLE, "The site now wears your house colours. You can choose another theme in the header." if themed else "")
    with st.container(key="qu_layout", horizontal=True):
        with st.container(key="qu_verdict"):
            bars = "".join(
                f"<li><div><span>{HOUSES[key].name}</span><strong>{percent}%</strong></div>"
                f'<div class="qu-track"><div style="width:{percent}%;background:{HOUSES[key].c}"></div></div></li>'
                for key, percent in ranking(questions, quiz["answers"])
            )
            verdict = "".join(
                f"<div><dt>{label}</dt><dd>{escape(text)}</dd></div>"
                for label, text in zip(VERDICT_LABELS, VERDICTS[house.key], strict=True)
            )
            st.html(
                f'<div class="qu-house">{icon(house.icon, 64, "var(--km-t)")}<h2>{house.name}</h2></div>'
                f'<dl class="qu-verdict">{verdict}</dl>'
            )
            st.html(f'<h3>House match</h3><ul class="qu-bars">{bars}</ul>')
            with st.container(key="qu_result_buttons", horizontal=True):
                if st.button("See characters from your house", key="qu_characters", type="primary"):
                    open_house(house.key)
                    st.switch_page("views/characters.py", query_params={"house": st.session_state["house"]})
                st.button("Start again", key="qu_restart", on_click=restart)
        with st.container(key="qu_side", width=390):
            profile_card("Your profile", questions, quiz["answers"], height=290)


def main() -> None:
    questions, _ = load_quiz()
    quiz = st.session_state["quiz"]
    st.html(f"<style>{CSS}</style>")
    if quiz["done"]:
        result_screen(questions, quiz)
        return
    # Klucz przycisku `qu_next` jest w stanie tylko wtedy, gdy poprzedni przebieg pokazał
    # pytanie: Streamlit usuwa go po przejściu na inną stronę. Dlatego powrót na Tiarę
    # zaczyna się od ekranu startowego z „Wróć do pytania N”.
    if st.session_state.get("qu_open") or "qu_next" in st.session_state:
        question_screen(questions, quiz)
        st.session_state["qu_open"] = False
    else:
        start_screen(quiz)


main()

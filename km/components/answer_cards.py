"""Cztery karty odpowiedzi quizu jako grupa radiowa (komponent v2)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

import streamlit as st

from km.ui import COMPONENT_CSS, icon

_HTML = '<div class="cards" role="radiogroup"></div>'

_CSS = COMPONENT_CSS + """
.cards { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.card {
  display: flex; flex-direction: column; align-items: flex-start; justify-content: space-between; gap: 20px;
  min-height: 150px; padding: 22px; text-align: left; border-radius: 16px;
  background: var(--km-card); border: 1px solid var(--km-line);
  transition: border-color 150ms;
}
.card:hover { border-color: var(--km-t); }
/* Grubsza ramka zabiera piksel z odstępu, więc treść się nie przesuwa. */
.card[aria-checked="true"] { padding: 21px; background: #FFF6E0; border: 2px solid var(--km-t); font-weight: 600; }
.text { font-size: 16px; line-height: 1.4; }
@media (max-width: 599.98px) {
  .cards { grid-template-columns: 1fr; }
  .card { min-height: 110px; }
}
"""

_JS = """
const buildCard = (answer) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'card';
  button.dataset.id = answer.id;
  button.setAttribute('role', 'radio');
  button.setAttribute('aria-label', answer.text);
  button.insertAdjacentHTML('afterbegin', answer.icon);
  const text = document.createElement('span');
  text.className = 'text';
  text.textContent = answer.text;
  button.append(text);
  return button;
};

export default function ({ data, parentElement, setTriggerValue }) {
  const group = parentElement.querySelector('.cards');
  const isNew = group.kmQuestion !== data.question;
  if (isNew) {
    group.setAttribute('aria-label', data.label);
    group.replaceChildren(...data.answers.map(buildCard));
    group.kmQuestion = data.question;
  }

  const cards = [...group.querySelectorAll('.card')];
  // Jeden przystanek tabulatora: wybrana karta, a bez wyboru pierwsza.
  const show = (id) => {
    const checked = cards.find((card) => card.dataset.id === id);
    cards.forEach((card) => {
      card.setAttribute('aria-checked', String(card === checked));
      card.tabIndex = card === (checked ?? cards[0]) ? 0 : -1;
    });
    return checked ?? cards[0];
  };
  const current = show(data.selected);
  // Przycisk, który zmienił pytanie, znika albo jest wyłączony. Fokus przechodzi na odpowiedzi.
  if (isNew) current.focus();

  const pick = (card) => {
    show(card.dataset.id);
    setTriggerValue('picked', { question: data.question, answer: card.dataset.id });
  };
  // Enter i Spacja na przycisku same wywołują kliknięcie.
  group.onclick = (event) => {
    const card = event.target.closest('.card');
    if (card) pick(card);
  };
  group.onkeydown = (event) => {
    // Przytrzymany Enter z „Następne pytanie” nie może wybrać odpowiedzi w nowym pytaniu.
    if (event.repeat && event.key === 'Enter') event.preventDefault();
    const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[event.key];
    const index = cards.indexOf(event.target.closest('.card'));
    if (!step || index < 0) return;
    event.preventDefault();
    const next = cards[(index + step + cards.length) % cards.length];
    next.focus();
    pick(next);
  };
}
"""

_component = st.components.v2.component("km_answer_cards", html=_HTML, css=_CSS, js=_JS)


def answer_cards(question: Mapping, selected: str | None, *, key: str, on_pick: Callable[[str, str], None]) -> None:
    """Rysuje odpowiedzi jednego pytania (rekord z `load_quiz()`).

    Wybór trzyma strona. `on_pick(question_id, answer_id)` działa przed kolejnym
    przebiegiem. Strzałki od razu przenoszą wybór, a Enter i Spacja wybierają kartę
    z fokusem. Po zmianie pytania fokus trafia na wybraną albo pierwszą kartę.
    """

    def picked() -> None:
        value = st.session_state[key].get("picked")
        if value:
            on_pick(value["question"], value["answer"])

    _component(
        key=key,
        data={
            "question": question["id"],
            "label": question["text"],
            "selected": selected,
            "answers": [
                {"id": answer["id"], "text": answer["text"], "icon": icon(answer["icon"], 32, "var(--km-t)")}
                for answer in question["answers"]
            ],
        },
        on_picked_change=picked,
    )

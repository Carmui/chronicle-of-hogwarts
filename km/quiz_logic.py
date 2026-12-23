"""Logika quizu Tiary Przydziału. Czyste funkcje, bez Streamlita.

`questions` to rekordy z `data/quiz.json`, a `answers` to `{question_id: answer_id}`.
Każdy wynik liczymy od nowa z całej listy odpowiedzi, więc zmiana odpowiedzi
niczego nie musi odejmować. Odpowiedzi, których nie ma w danych, są pomijane.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence

PRIMARY_POINTS = 2
SECONDARY_POINTS = 1

# Kolejność cech to ostatnia reguła remisu i kolejność osi radaru.
TRAIT_HOUSE: dict[str, str] = {
    "courage": "gryffindor",
    "wisdom": "ravenclaw",
    "loyalty": "hufflepuff",
    "ambition": "slytherin",
}
TRAIT_LABELS: dict[str, str] = {
    "courage": "Odwaga",
    "wisdom": "Wiedza",
    "loyalty": "Lojalność",
    "ambition": "Ambicja",
}

# Opis dopasowania: po jednym zdaniu na każdy podpis z VERDICT_LABELS.
VERDICT_LABELS = ("Odruch", "Działanie", "Dom")
VERDICTS: dict[str, tuple[str, str, str]] = {
    "gryffindor": (
        "Najpierw robisz krok, a dopiero potem sprawdzasz, czy była tam podłoga.",
        "Gdy inni jeszcze się naradzają, ty już stoisz po drugiej stronie drzwi.",
        "W tym domu nikt nie zapyta, czy się boisz, tylko czy idziesz.",
    ),
    "slytherin": (
        "Widzisz cel wcześniej niż inni i umiesz poczekać na dobry moment.",
        "Nie zdradzasz planów, dopóki nie są gotowe, a potem doprowadzasz je do końca.",
        "Wśród ludzi, którzy też mierzą wysoko, łatwo znajdziesz sojuszników.",
    ),
    "ravenclaw": (
        "Zagadka nie daje ci spać, dopóki nie wiesz, jak działa.",
        "Zanim coś zrobisz, sprawdzasz źródła, a zanim uwierzysz, zadajesz jeszcze jedno pytanie.",
        "Trafiasz tam, gdzie rozmowy o książkach trwają do świtu.",
    ),
    "hufflepuff": (
        "Pamiętasz o tych, o których reszta zapomniała, i zostajesz, gdy trzeba posprzątać.",
        "Nie robisz z tego wielkiej sprawy, więc ludzie po prostu na tobie polegają.",
        "Twój dom ceni pracę, która nie potrzebuje oklasków.",
    ),
}


def _chosen(questions: Sequence[Mapping], answers: Mapping[str, str]) -> Iterator[Mapping]:
    """Wybrane odpowiedzi w kolejności pytań."""
    for question in questions:
        for answer in question["answers"]:
            if answer["id"] == answers.get(question["id"]):
                yield answer


def score(questions: Sequence[Mapping], answers: Mapping[str, str]) -> dict[str, int]:
    """Punkty każdej cechy: 2 za `primary`, 1 za `secondary`."""
    points = dict.fromkeys(TRAIT_HOUSE, 0)
    for answer in _chosen(questions, answers):
        points[answer["primary"]] += PRIMARY_POINTS
        if answer["secondary"]:
            points[answer["secondary"]] += SECONDARY_POINTS
    return points


def _winning_trait(questions: Sequence[Mapping], answers: Mapping[str, str]) -> str:
    points = score(questions, answers)
    best = max(points.values())
    tied = [trait for trait in TRAIT_HOUSE if points[trait] == best]
    for answer in reversed(list(_chosen(questions, answers))):
        if answer["primary"] in tied:
            return answer["primary"]
    return tied[0]


def winner(questions: Sequence[Mapping], answers: Mapping[str, str]) -> str:
    """Klucz domu z największą sumą punktów.

    Remis wygrywa cecha, która była `primary` w najpóźniejszym pytaniu, a gdy żadna
    z remisujących nią nie była, pierwsza w kolejności `TRAIT_HOUSE`.
    """
    return TRAIT_HOUSE[_winning_trait(questions, answers)]


def percentages(scores: Mapping[str, int]) -> dict[str, int]:
    """Procent dopasowania do domów (klucze domów) metodą największych reszt.

    Suma wynosi dokładnie 100, a bez punktów wszystkie wartości to 0. Przy równych
    resztach dodatkowy punkt dostaje cecha, która jest wcześniej w `scores`.
    """
    total = sum(scores.values())
    if total == 0:
        return {TRAIT_HOUSE[trait]: 0 for trait in scores}
    # Dzielenie całkowite z resztą: bez błędów zaokrągleń liczb zmiennoprzecinkowych.
    parts = {trait: divmod(points * 100, total) for trait, points in scores.items()}
    result = {trait: whole for trait, (whole, _) in parts.items()}
    missing = 100 - sum(result.values())
    for trait in sorted(parts, key=lambda trait: -parts[trait][1])[:missing]:
        result[trait] += 1
    return {TRAIT_HOUSE[trait]: value for trait, value in result.items()}


def ranking(questions: Sequence[Mapping], answers: Mapping[str, str]) -> list[tuple[str, int]]:
    """Domy z procentami, malejąco. Zwycięzca jest zawsze pierwszy, także po remisie."""
    points = score(questions, answers)
    first = _winning_trait(questions, answers)
    ordered = {first: points[first], **points}
    return sorted(percentages(ordered).items(), key=lambda item: -item[1])


def radar(questions: Sequence[Mapping], answers: Mapping[str, str]) -> dict[str, float]:
    """Wartości osi radaru od 0 do 1: punkty cechy / (2 × liczba odpowiedzi)."""
    count = len(list(_chosen(questions, answers)))
    limit = PRIMARY_POINTS * max(count, 1)
    return {trait: min(points / limit, 1.0) for trait, points in score(questions, answers).items()}

"""Motywy domów: tokeny, aktywny dom sesji, zmienne CSS i style wspólne.

To jedyne miejsce z selektorami wnętrza Streamlita (`data-testid`) i elementów
wspólnych (`.st-key-km_*`). Strony stylują własne układy w `views/*.py` przez
`.st-key-<prefiks strony>*`, a komponenty v2 korzystają ze zmiennych `--km-*`.
"""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class House:
    """Tokeny jednego domu (spec/zasady.md §4)."""

    key: str
    name: str
    d: str  # ciemny
    dd: str  # najciemniejszy
    t: str  # główny
    c: str  # kolor danych, należy do domu, nie do motywu
    on_c: str  # inicjały i ikony na `c`
    icon: str  # nazwa pliku w static/icons/


COMMON: dict[str, str] = {
    "bg": "#F8F2E4",
    "card": "#FFFDF7",
    "line": "#E8DEC6",
    "ink": "#2B2622",
    "ink2": "#5F564E",
    "on_dark": "#F6EFDD",
    "a": "#FFFFFF",  # akcent, tylko kształty na `d` i `dd`
    "wood": "#A9814F",
    "wood_dark": "#8A6438",
    "neutral": "#7A6F66",
    "on_neutral": "#FFFFFF",
}

HOUSES: dict[str, House] = {
    "gryffindor": House(
        "gryffindor", "Gryffindor",
        d="#651519", dd="#3E0B0F", t="#A3262A",
        c="#A3262A", on_c="#FFFFFF", icon="lion",
    ),
    "slytherin": House(
        "slytherin", "Slytherin",
        d="#14493A", dd="#0A2B22", t="#1F7A55",
        c="#1F7A55", on_c="#FFFFFF", icon="snake",
    ),
    "ravenclaw": House(
        "ravenclaw", "Ravenclaw",
        d="#1B3463", dd="#0E1D3B", t="#2F5FA8",
        c="#2F5FA8", on_c="#FFFFFF", icon="eagle",
    ),
    "hufflepuff": House(
        "hufflepuff", "Hufflepuff",
        d="#3D3224", dd="#221B12", t="#8F6000",
        c="#C98A0A", on_c=COMMON["ink"], icon="badger",
    ),
}

DEFAULT_HOUSE = "gryffindor"
SKIP_LABEL = "Przejdź do treści"

# Podpis pod wykresem. Ten sam styl na stronie i w komponentach v2 (km.ui.COMPONENT_CSS).
SAMPLE_CSS = ".km-sample { margin: 0; font-size: 12.5px; line-height: 1.5; color: var(--km-ink2); }"

# Selektory wnętrza Streamlita.
KEY_CLASS = "st-key-"  # przedrostek klasy, którą Streamlit nadaje kluczom
SEL_APP = '[data-testid="stApp"]'
SEL_TOOLBAR = '[data-testid="stHeader"]'
SEL_SKIP = '[data-testid="stSkipToContent"]'
SEL_SCROLLER = '[data-testid="stMain"]'  # to on się przewija, nie dokument
SEL_MAIN = '[data-testid="stMainBlockContainer"]'
SEL_BLOCK = '[data-testid="stVerticalBlock"]'
SEL_LAYOUT = '[data-testid="stLayoutWrapper"]'  # opakowanie każdego st.container
SEL_ELEMENT = '[data-testid="stElementContainer"]'
SEL_LINK = '[data-testid="stPageLink-NavLink"]'
SEL_PRIMARY = '[data-testid="stBaseButton-primary"]'
SEL_SECONDARY = '[data-testid="stBaseButton-secondary"]'
SEL_TERTIARY = '[data-testid="stBaseButton-tertiary"]'
SEL_BUTTON_ANY = '[data-testid^="stBaseButton-"]'
SEL_INPUT = '[data-testid="stTextInputRootElement"]'
SEL_ALERT = '[data-testid="stAlertContainer"]'

# Selektory elementów wspólnych. Klucze nadają app.py i km/ui.py.
SEL_HEADER = ".st-key-km_header"
SEL_LOGO = ".st-key-km_logo"
SEL_MENU = ".st-key-km_menu"
SEL_NAV_ACTIVE = ".st-key-km_nav_active"
SEL_THEME = ".st-key-km_theme"
SEL_HOUSE_BUTTON = '[class*="st-key-km_house_"]'
SEL_PAGE = ".st-key-km_page"
SEL_FOOTER = ".st-key-km_footer"
SEL_A11Y = ".st-key-km_a11y"
SEL_PILLS = '[class*="st-key-km_pills_"]'
SEL_PILL = '[class*="st-key-km_pill_"]'
SEL_ACTIVE_FILTER = '[class*="st-key-km_active_"]'
SEL_EMPTY = '[class*="st-key-km_empty_"]'


def get_house() -> House:
    """Aktywny dom sesji. Bez ustawionego stanu zwraca dom domyślny."""
    return HOUSES.get(st.session_state.get("house"), HOUSES[DEFAULT_HOUSE])


def set_house(key: str) -> None:
    """Ustawia motyw sesji i parametr `?dom=`. Nieznany klucz jest ignorowany.

    Nagłówek i style powstają przed treścią strony, więc wywołuj ją w callbacku:

        st.button("Poznaj swój dom", on_click=set_house, args=("slytherin",))

    W treści strony trzeba po niej odświeżyć skrypt, ale tylko przy zmianie domu,
    bo inaczej `st.rerun()` działałby w kółko:

        if get_house().key != "slytherin":
            set_house("slytherin")
            st.rerun()
    """
    if key not in HOUSES:
        return
    st.session_state["house"] = key
    st.query_params["dom"] = key


def contrast_ratio(fg: str, bg: str) -> float:
    """Kontrast WCAG 2.x dwóch kolorów `#RRGGBB` (od 1 do 21)."""

    def luminance(color: str) -> float:
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    lighter, darker = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def _variables(house: House) -> str:
    values = {
        "d": house.d,
        "dd": house.dd,
        "t": house.t,
        "a": COMMON["a"],
        "bg": COMMON["bg"],
        "card": COMMON["card"],
        "line": COMMON["line"],
        "ink": COMMON["ink"],
        "ink2": COMMON["ink2"],
        "on-dark": COMMON["on_dark"],
        # Marginesy treści. Strona, która ma sięgać krawędzi okna, odejmuje je
        # ujemnym marginesem, np. margin-right: calc(-1 * var(--km-gutter)).
        "gutter": "40px",
        "page-top": "32px",
    }
    return "".join(f"--km-{name}:{value};" for name, value in values.items())


def icon_mask(name: str) -> str:
    """Deklaracje CSS, które nadają elementowi kształt ikony z `static/icons/`.

    Dla kontrolek, do których nie da się wstawić `km.ui.icon()`, np. `st.button`
    i `st.text_input`. Kolor ikony to tło, a rozmiar ustawia strona:

        .st-key-ma_up button::before {{
          content: ""; width: 20px; height: 20px; background: currentColor; {icon_mask("arrow-up")}
        }}
    """
    url = f'url("app/static/icons/{name}.svg")'
    return f"-webkit-mask:{url} center/contain no-repeat;mask:{url} center/contain no-repeat;"


def _base_css() -> str:
    return f"""
{SEL_APP} {{ background: var(--km-bg); color: var(--km-ink); font-family: Inter, sans-serif; }}
{SEL_APP} :is(h1, h2, h3) {{
  font-family: Gelasio, serif; font-weight: 700; color: var(--km-t);
  letter-spacing: normal; line-height: 1.2; padding: 0; margin: 0;
}}
{SEL_APP} h1 {{ font-size: 44px; }}
{SEL_APP} h2 {{ font-size: 24px; }}
{SEL_APP} h3 {{ font-size: 20px; }}
{SEL_APP} :is(button, a):focus-visible {{
  outline: 2px solid var(--km-t) !important; outline-offset: 2px; box-shadow: none !important;
}}
{SEL_TOOLBAR} {{ display: none; }}
{SEL_SKIP} {{ font-size: 0 !important; }}
{SEL_APP} {SEL_SKIP}:focus-visible {{ outline-color: var(--km-on-dark) !important; }}
{SEL_SKIP}::after {{ content: "{SKIP_LABEL}"; font-size: 15px; }}
{SEL_MAIN} {{ padding: 0; max-width: none; }}
{SEL_BLOCK}:has(> {SEL_LAYOUT} > {SEL_FOOTER}) {{ gap: 0; min-height: 100vh; }}
{SEL_PAGE} {{ padding: var(--km-page-top) var(--km-gutter) var(--km-gutter); }}
{SEL_PAGE}:focus-visible {{ outline: 2px solid var(--km-t); outline-offset: -4px; }}
{SEL_LAYOUT}:has(> {SEL_FOOTER}) {{ margin-top: auto; }}
{SEL_FOOTER} {{ padding: 0 var(--km-gutter) 20px; }}
{SEL_A11Y} {{ display: none; }}
.km-page-header p {{ margin: 8px 0 0; font-size: 16px; line-height: 1.5; color: var(--km-ink); }}
.km-page-header p strong {{ font-weight: 600; color: var(--km-t); }}
.km-footer {{ margin: 0; font-size: 12.5px; line-height: 1.5; color: var(--km-ink2); }}
{SAMPLE_CSS}
.km-sr {{
  position: absolute; width: 1px; height: 1px; overflow: hidden;
  clip-path: inset(50%); white-space: nowrap;
}}
"""


def _controls_css() -> str:
    dots = "\n".join(
        f'{SEL_PILL}[class*="_dot_{house.key}"] button::before '
        f'{{ content: ""; width: 10px; height: 10px; border-radius: 50%; flex: none; background: {house.c}; }}'
        for house in HOUSES.values()
    )
    return f"""
{SEL_BUTTON_ANY} {{
  border-radius: 10px; min-height: 40px; padding: 8px 18px; box-shadow: none;
  font-weight: 500; font-size: 15px; transition: background-color 150ms, border-color 150ms;
}}
{SEL_BUTTON_ANY} p {{ font-size: 15px; font-weight: inherit; }}
{SEL_PRIMARY} {{ background: var(--km-t); border: 1px solid var(--km-t); color: #FFFFFF; }}
{SEL_PRIMARY}:is(:hover, :active, :focus) {{ background: var(--km-d); border-color: var(--km-d); color: #FFFFFF; }}
{SEL_SECONDARY} {{ background: var(--km-card); border: 1px solid var(--km-line); color: var(--km-ink); }}
{SEL_SECONDARY}:is(:hover, :active, :focus) {{
  background: var(--km-card); border-color: var(--km-t); color: var(--km-ink);
}}
{SEL_TERTIARY} {{ background: transparent; border: 0; color: var(--km-ink2); }}
{SEL_TERTIARY}:is(:hover, :active, :focus) {{ background: transparent; color: var(--km-t); }}
{SEL_BUTTON_ANY}:disabled {{ opacity: .5; cursor: not-allowed; }}

{SEL_INPUT} {{ background: var(--km-card); border: 1px solid var(--km-line); border-radius: 10px; }}
{SEL_INPUT}:focus-within {{ border-color: var(--km-t); box-shadow: 0 0 0 1px var(--km-t); }}
{SEL_INPUT} :is(div, input) {{ background: transparent; }}
{SEL_INPUT} input {{ font-size: 15px; color: var(--km-ink); caret-color: var(--km-t); }}
{SEL_INPUT} input::placeholder {{ color: var(--km-ink2); opacity: 1; }}

{SEL_ALERT} {{
  background: var(--km-card); border: 1px solid var(--km-t); border-radius: 16px; color: var(--km-ink);
}}

{SEL_PILLS} {{ gap: 8px; }}
{SEL_PILL} button {{ border-radius: 999px; padding: 6px 16px; gap: 8px; min-height: 38px; }}
{SEL_PILL} button p {{ white-space: nowrap; }}
{SEL_PILL} {SEL_PRIMARY}, {SEL_PILL} {SEL_PRIMARY}:is(:hover, :active, :focus) {{
  background: var(--km-d); border-color: var(--km-d); color: var(--km-on-dark);
}}
{dots}

{SEL_ACTIVE_FILTER} {{
  width: fit-content; gap: 10px; padding: 0 16px; min-height: 38px; border-radius: 999px;
  background: var(--km-card); border: 1px solid var(--km-line); font-size: 15px;
}}
{SEL_ACTIVE_FILTER} button {{ padding: 0; min-height: 36px; color: var(--km-t); }}

{SEL_EMPTY} {{ align-items: center; gap: 14px; padding: 40px 20px; text-align: center; }}
.km-empty {{ margin: 0; font-size: 16px; color: var(--km-ink2); }}
"""


def _header_css() -> str:
    houses = "\n".join(
        f".st-key-km_house_{house.key} button {{ background: {house.c} !important; color: {house.on_c} !important; }}\n"
        f".st-key-km_house_{house.key} button::before {{ {icon_mask(house.icon)} }}"
        for house in HOUSES.values()
    )
    return f"""
{SEL_LAYOUT}:has(> {SEL_HEADER}) {{ flex: none; }}
{SEL_HEADER} {{
  flex: none; height: 76px; padding: 0 40px; gap: 34px; flex-wrap: nowrap; background: var(--km-dd); color: var(--km-on-dark);
}}
{SEL_HEADER} :is(button, a):focus-visible {{ outline-color: var(--km-on-dark) !important; }}
:is({SEL_LOGO}, {SEL_MENU}, {SEL_THEME}) {{ flex-wrap: nowrap; }}
{SEL_HEADER} {SEL_LAYOUT} {{ width: auto; min-width: 0; flex: none; }}
{SEL_HEADER} {SEL_ELEMENT} {{ margin: 0; }}
{SEL_HEADER} {SEL_LINK} {{ margin: 0; padding: 0; border-radius: 0; background: transparent !important; }}
{SEL_HEADER} {SEL_LINK} :is(span, div, p, strong) {{
  color: var(--km-on-dark); font-size: inherit; font-weight: inherit; overflow: visible;
}}

{SEL_LOGO} {SEL_LINK} {{ gap: 10px; font-family: Gelasio, serif; font-weight: 700; font-size: 24px; white-space: nowrap; }}
{SEL_LOGO} {SEL_LINK} :is(span, div, p, strong) {{ font-family: inherit; }}
{SEL_LOGO} {SEL_LINK}::before {{
  content: ""; width: 26px; height: 26px; flex: none; background: var(--km-a); {icon_mask("moon")}
}}

{SEL_MENU} {{ gap: 34px; }}
{SEL_MENU} {SEL_LINK} {{ position: relative; height: 76px; font-weight: 500; font-size: 15px; }}
{SEL_MENU} {SEL_LINK} span {{ opacity: .8; }}
{SEL_MENU} {SEL_LINK}:hover span, {SEL_NAV_ACTIVE} {SEL_LINK} span {{ opacity: 1 !important; }}
/* Link ma wysokość całego paska, więc obrys na nim byłby ucięty. Rysujemy go wokół tekstu. */
{SEL_MENU} {SEL_LINK}:focus-visible {{ outline: none !important; }}
{SEL_MENU} {SEL_LINK}:focus-visible span {{ opacity: 1; }}
{SEL_MENU} {SEL_LINK}:focus-visible p {{ outline: 2px solid var(--km-on-dark); outline-offset: 2px; }}
{SEL_NAV_ACTIVE} {SEL_LINK}::after {{
  content: ""; position: absolute; left: 0; right: 0; bottom: 14px; height: 3px; background: var(--km-a);
}}

{SEL_HEADER} {SEL_LAYOUT}:has(> {SEL_THEME}) {{ margin-left: auto; }}
{SEL_THEME} {{ gap: 8px; }}
.km-theme-name {{ margin-right: 8px; font-size: 15px; white-space: nowrap; color: var(--km-on-dark); }}
.km-theme-name strong {{ font-weight: 600; }}
{SEL_HOUSE_BUTTON} button {{
  position: relative; width: 38px; height: 38px; min-height: 38px; padding: 0; border: 0; border-radius: 50%;
}}
{SEL_HOUSE_BUTTON} button::before {{
  content: ""; position: absolute; inset: 6px; background: currentColor;
}}
{SEL_HOUSE_BUTTON} button p {{
  position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap;
}}
{SEL_HOUSE_BUTTON} {SEL_PRIMARY} {{ box-shadow: 0 0 0 2px var(--km-dd), 0 0 0 4px var(--km-a) !important; }}
{SEL_HOUSE_BUTTON} button:focus-visible {{ outline-offset: 5px; }}
{houses}

@media (max-width: 1439.98px) {{
  {SEL_LOGO} {SEL_LINK} {{ font-size: 20px; }}
  {SEL_MENU} {{ gap: 22px; }}
  {SEL_THEME} {SEL_ELEMENT}:has(.km-theme-name) {{ position: absolute; }}
  .km-theme-name {{
    position: absolute; width: 1px; height: 1px; margin: 0; overflow: hidden; clip-path: inset(50%);
  }}
}}
@media (max-width: 1159.98px) {{
  {SEL_HEADER} {{ gap: 18px; padding: 0 20px; }}
  {SEL_MENU} {{ gap: 14px; }}
  {SEL_HEADER} {SEL_LAYOUT}:has(> {SEL_MENU}), {SEL_MENU} {SEL_LAYOUT} {{ flex: 0 1 auto; min-width: min-content; }}
  {SEL_MENU} {SEL_LINK} :is(span, div, p) {{
    white-space: normal; line-height: 1.2; overflow-wrap: normal; word-break: normal;
  }}
}}
@media (max-width: 899.98px) {{
  :root {{ --km-gutter: 20px; }}
  {SEL_HEADER} {{ height: auto; flex-wrap: wrap; gap: 0 18px; padding: 14px 20px; }}
  {SEL_HEADER} {SEL_LAYOUT}:has(> {SEL_LOGO}) {{ flex: 0 0 100%; }}
  {SEL_HEADER} {SEL_LAYOUT}:has(> {SEL_MENU}) {{ flex: 1 1 0; min-width: 0; }}
  /* Gdy linki się nie mieszczą, przewijają się w poziomie w swoim rzędzie. */
  {SEL_MENU} {{ gap: 18px; overflow-x: auto; overflow-y: hidden; padding: 0 4px; margin: 0 -4px; scrollbar-width: none; }}
  {SEL_MENU} {SEL_LAYOUT} {{ flex: none; }}
  {SEL_MENU} {SEL_LINK} {{ height: 44px; }}
  {SEL_NAV_ACTIVE} {SEL_LINK}::after {{ bottom: 4px; }}
  {SEL_MENU} {SEL_LINK} :is(span, div, p) {{ white-space: nowrap; }}
}}
"""


_REDUCED_MOTION = """
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
"""


def inject_css() -> None:
    """Wstawia zmienne motywu i style wspólne. Wywoływane raz na przebieg w app.py."""
    css = (
        f":root {{ {_variables(get_house())} }}"
        + _base_css()
        + _controls_css()
        + _header_css()
        + _REDUCED_MOTION
    )
    st.html(f"<style>{css}</style>")

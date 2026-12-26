"""Zrzuty stron: strona × dom × szerokość okna.

    .venv\\Scripts\\python.exe tools\\screenshot.py --page home --house all --width all

Bez `--url` uruchamia aplikację na wolnym porcie i zamyka ją po pracy. Kończy się
kodem 1, gdy któregoś zrzutu nie udało się zrobić. Z `serve`, `open_page` i
`scroll_width` korzystają też testy Playwright.
"""

from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Error, Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from km.theme import HOUSES, SEL_APP, SEL_PAGE, SEL_SCROLLER  # noqa: E402

PAGES = ("home", "characters", "spells", "map", "sorting-hat")
WIDTHS = (1280, 1600)
HEIGHT = 1000
START_TIMEOUT_S = 60


@contextmanager
def serve(script: Path = ROOT / "app.py", env: dict[str, str] | None = None) -> Iterator[str]:
    """Uruchamia Streamlita na wolnym porcie, zwraca adres i zamyka go po użyciu."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    command = [
        sys.executable, "-m", "streamlit", "run", str(script),
        "--server.port", str(port), "--server.headless", "true",
        "--server.fileWatcherType", "none",
    ]  # fmt: skip
    path = os.pathsep.join(filter(None, [str(ROOT), os.environ.get("PYTHONPATH")]))
    with tempfile.TemporaryFile() as log:
        process = subprocess.Popen(
            command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
            env={**os.environ, "PYTHONPATH": path, **(env or {})},
        )  # fmt: skip
        url = f"http://localhost:{port}"
        try:
            deadline = time.monotonic() + START_TIMEOUT_S
            while not _healthy(url):
                if process.poll() is not None or time.monotonic() > deadline:
                    log.seek(0)
                    output = log.read().decode("utf-8", "replace")
                    raise RuntimeError(f"Streamlit nie wystartował:\n{output}")
                time.sleep(0.2)
            yield url
        finally:
            process.terminate()
            process.wait(timeout=15)


def _healthy(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/_stcore/health", timeout=2) as response:
            return response.status == 200
    except OSError:
        return False


def wait_ready(page: Page) -> None:
    """Czeka, aż skrypt Streamlita skończy przebieg, a fonty się wczytają."""
    page.wait_for_selector(f'{SEL_APP}[data-test-script-state="notRunning"]')
    page.evaluate("document.fonts.ready.then(() => true)")
    page.wait_for_timeout(250)  # przejścia CSS trwają 150 ms


def open_page(page: Page, url: str, name: str = "home", house: str | None = None) -> None:
    """Otwiera stronę aplikacji i czeka na koniec rysowania.

    Kontener strony pojawia się przed końcem przebiegu, więc o końcu decyduje `wait_ready`.
    """
    path = "" if name == "home" else name
    query = f"?house={house}" if house else ""
    page.goto(f"{url.rstrip('/')}/{path}{query}")
    page.wait_for_selector(SEL_PAGE)
    wait_ready(page)


def scroll_width(page: Page) -> int:
    """Szerokość treści strony w px. Większa od szerokości okna oznacza poziome przewijanie.

    Samo `document.documentElement.scrollWidth` nie wystarcza: Streamlit przewija
    treść we własnym elemencie, więc dokument ma zawsze szerokość okna.
    """
    return page.evaluate(
        """(selector) => {
          const main = document.querySelector(selector);
          const overflow = main ? main.scrollWidth - main.clientWidth : 0;
          return Math.max(document.documentElement.scrollWidth, innerWidth + overflow);
        }""",
        SEL_SCROLLER,
    )


def screenshot_full(page: Page, target: Path) -> None:
    """Zrzut całej strony. Wysokość okna (`100vh`) zostaje bez zmian."""
    page.evaluate(
        """(selector) => {
          for (let e = document.querySelector(selector); e; e = e.parentElement) {
            e.style.setProperty('position', 'static', 'important');
            e.style.setProperty('overflow', 'visible', 'important');
            e.style.setProperty('height', 'auto', 'important');
          }
        }""",
        SEL_SCROLLER,
    )
    page.screenshot(path=target, full_page=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Zrzuty stron aplikacji.")
    parser.add_argument("--page", required=True, choices=PAGES)
    parser.add_argument("--house", default="all", choices=[*HOUSES, "all"])
    parser.add_argument("--width", default="all", choices=[*map(str, WIDTHS), "all"])
    parser.add_argument("--url", help="adres działającej aplikacji")
    parser.add_argument("--out", type=Path, default=ROOT / "raporty" / "zrzuty")
    args = parser.parse_args()

    houses = list(HOUSES) if args.house == "all" else [args.house]
    widths = WIDTHS if args.width == "all" else (int(args.width),)
    args.out.mkdir(parents=True, exist_ok=True)
    missing = []

    def capture(url: str) -> None:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for house in houses:
                for width in widths:
                    target = args.out / f"{args.page}-{house}-{width}.png"
                    # Stary plik nie może udawać świeżego zrzutu.
                    target.unlink(missing_ok=True)
                    page = browser.new_page(viewport={"width": width, "height": HEIGHT})
                    try:
                        open_page(page, url, args.page, house)
                        content_width = scroll_width(page)
                        screenshot_full(page, target)
                    except Error as error:
                        missing.append(target.name)
                        print(f"BŁĄD {target.name}: {error}", file=sys.stderr)
                    else:
                        print(f"{target} scrollWidth={content_width}")
                        if content_width > width:
                            print(f"OSTRZEŻENIE {target.name}: scrollWidth {content_width} > {width}")
                    finally:
                        page.close()
            browser.close()

    if args.url:
        capture(args.url)
    else:
        with serve() as url:
            capture(url)

    if missing:
        print(f"Brakuje zrzutów: {', '.join(missing)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Konsola Windows bywa w innym kodowaniu niż UTF-8.
    sys.stdout.reconfigure(errors="replace")
    sys.stderr.reconfigure(errors="replace")
    raise SystemExit(main())

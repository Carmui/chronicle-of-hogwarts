"""Wspólne fixtures.

- `data_dir`: kopia `data/` w katalogu tymczasowym, wskazana przez `KM_DATA_DIR`.
- `app_url`: adres aplikacji uruchomionej raz na sesję testów na wolnym porcie.
- `browser`: Chromium z Playwrighta; każdy test otwiera własny kontekst.
"""

import shutil
import sys
from pathlib import Path

import pytest
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    target = tmp_path / "data"
    shutil.copytree(ROOT / "data", target)
    monkeypatch.setenv("KM_DATA_DIR", str(target))
    st.cache_data.clear()
    yield target
    st.cache_data.clear()


@pytest.fixture(scope="session")
def app_url():
    from tools.screenshot import serve

    with serve() as url:
        yield url


@pytest.fixture(scope="session")
def browser():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        yield chromium
        chromium.close()

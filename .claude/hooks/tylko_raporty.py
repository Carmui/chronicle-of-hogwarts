"""Hook PreToolUse dla agentów sprawdzających: zapis tylko w raporty/.

Czyta JSON zdarzenia ze stdin. Ścieżkę spoza raporty/ blokuje kodem 2,
a powód trafia do agenta przez stderr. Claude Code blokuje tylko przy kodzie 2,
więc każdy nieoczekiwany błąd też kończy się kodem 2. Tylko biblioteka standardowa.
"""

import json
import os
import sys
from pathlib import Path


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("Hook tylko_raporty: niepoprawne dane wejściowe, zapis zablokowany.", file=sys.stderr)
        return 2

    file_path = (event.get("tool_input") or {}).get("file_path")
    if not file_path:
        print("Hook tylko_raporty: brak ścieżki pliku, zapis zablokowany.", file=sys.stderr)
        return 2

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".").resolve()
    allowed = root / "raporty"
    target = Path(file_path)
    if not target.is_absolute():
        target = root / target
    target = target.resolve()

    if target == allowed or allowed in target.parents:
        return 0

    print(
        f"Zapis zablokowany: {file_path}. Jako agent sprawdzający zapisujesz tylko w raporty/. "
        "Potrzebną zmianę opisz w raporcie.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    try:
        code = main()
    except Exception as exc:
        print(f"Hook tylko_raporty: błąd {type(exc).__name__}, zapis zablokowany.", file=sys.stderr)
        code = 2
    sys.exit(code)

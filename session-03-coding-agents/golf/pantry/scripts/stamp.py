"""Records that `make check` passed for the current source. Do not edit by hand."""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def digest() -> str:
    h = hashlib.sha256()
    for folder in ("pantry", "tests"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            h.update(path.relative_to(ROOT).as_posix().encode())
            h.update(path.read_bytes())
    return h.hexdigest()


if __name__ == "__main__":
    (ROOT / ".check-stamp").write_text(digest() + "\n", encoding="utf-8")
    print("check: passed")

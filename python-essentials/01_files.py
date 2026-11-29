"""Write and read a text file using pathlib."""

from pathlib import Path
from tempfile import TemporaryDirectory


with TemporaryDirectory() as folder:
    notes = Path(folder) / "notes.txt"
    notes.write_text("Read a file.\nWrite a file.\n", encoding="utf-8")
    print(notes.read_text(encoding="utf-8"), end="")

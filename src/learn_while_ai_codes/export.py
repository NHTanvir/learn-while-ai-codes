"""Write concepts as an Anki-importable CSV file."""

from __future__ import annotations

import csv
import io
from typing import Any

ANKI_HEADER = "#separator:comma\n#html:false\n#columns:Front,Back,Tags\n#tags column:3\n"


def anki_csv(concepts: list[dict[str, Any]]) -> str:
    """Return CSV text with one card per concept."""
    out = io.StringIO()
    out.write(ANKI_HEADER)
    writer = csv.writer(out, quoting=csv.QUOTE_ALL, lineterminator="\n")
    for c in concepts:
        front = f"Explain in your own words: {c['name']}"
        back = f"Area: {c['area']}. Leitner box {c['box']} of 5."
        tags = " ".join(["lwac", str(c["area"]).replace(" ", "_")])
        writer.writerow([front, back, tags])
    return out.getvalue()

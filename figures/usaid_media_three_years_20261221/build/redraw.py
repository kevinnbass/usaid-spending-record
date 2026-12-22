#!/usr/bin/env python3
"""Count again and rebuild card.png, ALT.txt, card.json and the tables, then compare each with this folder's file.

    python3 -IB build/redraw.py [--rows FILE] [--out NEW_FOLDER]

Without --rows it reads ../usaid_media_label/record/inputs/rows_15153.csv of this repository."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import count_media
import redacted_art

FOLDER = HERE.parent


def outputs(rows):
    tables, years, places = count_media.tables(rows)
    s = count_media.spec(years, places)
    image, boxes = redacted_art.render(s, HERE / "fonts")
    png = BytesIO()
    image.save(png, format="PNG")
    return {**tables, "card.png": png.getvalue(), "card.json": count_media.text(dict(labels=s, lines=boxes)), "ALT.txt": count_media.alt(s)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rows", type=Path, default=FOLDER.parent / "usaid_media_label/record/inputs/rows_15153.csv")
    cli.add_argument("--out", type=Path)
    a = cli.parse_args()
    for line in (FOLDER / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256((FOLDER / name).read_bytes()).hexdigest() != digest:
            raise SystemExit("changed file: " + name)
    made, wrong = outputs(a.rows.read_bytes()), []
    for name, data in sorted(made.items()):
        same = (FOLDER / name).read_bytes() == data
        print("SAME " if same else "OTHER", name)
        wrong += [] if same else [name]
    if a.out:
        if a.out.resolve().is_relative_to(FOLDER):
            raise SystemExit("use a new folder outside this one")
        for name, data in made.items():
            (a.out / name).parent.mkdir(parents=True, exist_ok=True)
            (a.out / name).write_bytes(data)
    if wrong:
        raise SystemExit("redraw: DIFFERENT " + ", ".join(wrong))
    print("redraw: PASS")


if __name__ == "__main__":
    main()

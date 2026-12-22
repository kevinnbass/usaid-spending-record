#!/usr/bin/env python3
"""Count the partner list again and rebuild card.png, ALT.txt and card.json, then compare each with this folder's file.

    python3 -IB build/redraw.py [--partners FILE] [--out NEW_FOLDER]

Without --partners it reads ../usaid_largest_partners/record/partners_all.tsv of this repository."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import count_home
import parts_art

FOLDER = HERE.parent


def outputs(partners, parts):
    s = count_home.spec(count_home.partners(partners), parts)
    image, boxes = parts_art.render(s, HERE / "fonts")
    png = BytesIO()
    image.save(png, format="PNG")
    return {"card.png": png.getvalue(), "card.json": count_home.text(dict(labels=s, lines=boxes)), "ALT.txt": count_home.alt(s)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--partners", type=Path, default=FOLDER.parent / "usaid_largest_partners/record/partners_all.tsv")
    cli.add_argument("--out", type=Path)
    a = cli.parse_args()
    for line in (FOLDER / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256((FOLDER / name).read_bytes()).hexdigest() != digest:
            raise SystemExit("changed file: " + name)
    made, wrong = outputs(a.partners.read_bytes(), (FOLDER / "tables/parts.tsv").read_bytes()), []
    for name, data in sorted(made.items()):
        same = (FOLDER / name).read_bytes() == data
        print("SAME " if same else "OTHER", name)
        wrong += [] if same else [name]
    if a.out:
        if a.out.resolve().is_relative_to(FOLDER):
            raise SystemExit("use a new folder outside this one")
        a.out.mkdir(parents=True, exist_ok=True)
        for name, data in made.items():
            (a.out / name).write_bytes(data)
    if wrong:
        raise SystemExit("redraw: DIFFERENT " + ", ".join(wrong))
    print("redraw: PASS")


if __name__ == "__main__":
    main()

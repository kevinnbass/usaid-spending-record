#!/usr/bin/env python3
"""Cut the six crops of the card from the sheet, at 600 dots an inch, exactly the boxes of crops.tsv.

    python3 -IB build/crops.py SHEET.pdf NEW_FOLDER          (needs pdftoppm and pdftotext of poppler)

The sheet is originals/batch1/disinformation-activity-data-sheet-b61218963f8b.pdf of this repository."""
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SHEET, DPI = "b61218963f8b03f2f3b0137065096992aa7cec112d38c0b842b7245971e95e42", 600


def rows():
    return list(csv.DictReader((HERE / "crops.tsv").open(newline=""), delimiter="\t"))


def box(r, dpi):
    a, b, c, d = (float(r[k]) * dpi / 72 for k in ("left_pt", "top_pt", "right_pt", "bottom_pt"))
    return ["-r", str(dpi), "-f", r["page"], "-l", r["page"], "-x", str(round(a)), "-y", str(round(b)), "-W", str(round(c - a)), "-H", str(round(d - b))]


def words(sheet, r):
    """Every word of the sheet's text layer that stands in or touches the box."""
    run = subprocess.run(["pdftotext", *box(r, 72), sheet, "-"], capture_output=True, text=True, check=True)
    return " ".join(run.stdout.split())


def cut(sheet, out):
    if sha256(Path(sheet).read_bytes()).hexdigest() != SHEET:
        raise SystemExit("another file, not the sheet")
    out.mkdir(parents=True)
    for r in rows():
        subprocess.run(["pdftoppm", "-png", "-singlefile", *box(r, DPI), sheet, str(out / r["file"][:-4])], check=True)


if __name__ == "__main__":
    cut(sys.argv[1], Path(sys.argv[2]))

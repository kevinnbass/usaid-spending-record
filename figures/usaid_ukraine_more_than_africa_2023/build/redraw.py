#!/usr/bin/env python3
"""Count the tables of this folder again and rebuild CARD.png, ALT.txt and card.json, then compare each with this folder's file.

    python3 -IB build/redraw.py [--out NEW_FOLDER]"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import block_art

FOLDER = HERE.parent


def alt(blocks, boxes, opening):
    """The card in words, for readers who cannot see it."""
    out = [opening, ""]
    flat = lambda t: " ".join(t.split())
    for b in blocks:
        if b["kind"] == "text":
            out.append(flat(b["text"]))
        elif b["kind"] == "pair":
            out += [f"{flat(s['label'])}: {s['value']}." + (f" {flat(s['note'])}" if s["note"] else "") for s in b["sides"]]
        elif b["kind"] in ("bars", "rows"):
            out += [f"{r['label']}{' (' + r['note'] + ')' if r.get('note') else ''}: {r['value']}" for r in b["rows"]]
        elif b["kind"] == "lone":
            out.append(f"{b['label']}: {b['value']}. {b['note']}")
        elif b["kind"] == "years":
            out.append(f"Two bars a year, {b['names'][0]} and {b['names'][1]}, from {min(b['years'])} to {max(b['years'])}, with {b['strong']} marked.")
        elif b["kind"] == "picture":
            out.append(f"{b['where']}, a cut from the page with these words marked: “{b['words']}”")
    return ("\n".join(out) + "\n").encode()


def outputs(card, tables, pictures, fonts=HERE / "fonts"):
    blocks = card.card(tables, pictures)
    image, boxes = block_art.render(blocks, fonts, pictures)
    png = BytesIO()
    image.save(png, format="PNG")
    return {"CARD.png": png.getvalue(), "card.json": (json.dumps(dict(blocks=blocks, lines=boxes), ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode(), "ALT.txt": alt(blocks, boxes, card.ALT)}


def main():
    import count_card
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path)
    a = cli.parse_args()
    for line in (FOLDER / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256((FOLDER / name).read_bytes()).hexdigest() != digest:
            raise SystemExit("changed file: " + name)
    pictures = {p.name: p.read_bytes() for p in sorted((FOLDER / "page").glob("*"))}
    made, wrong = outputs(count_card, {n: (FOLDER / f"tables/{n}.tsv").read_bytes() for n in count_card.TABLES}, pictures), []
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

"""Draw a square card of two awards: the money, what the spending site prints, the name, and the same award on USAID's own sheet.

render(spec, fonts, crops) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom] box.
Layout only: every string comes from the caller, the crops are the sheet's own pixels with a translucent mark laid over them.
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
SITE, NAME = 1370, 1590                       # the slab of the spending site ends at the first, the name starts at the second (from the margin)
SLAB, MARK = "#e6e1d6", (246, 206, 186)       # the mark multiplies, so the letters under it keep their ink
TEXT = ("name", "measure", "principle", "source")
ROW = ("amount", "amount_label", "site_label", "site_words", "name_label", "name", "where", "sheet", "crops")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"rows"} or any(set(r) != set(ROW) for r in spec["rows"]) or len(spec["rows"]) != 2:
        raise ValueError("expected the exact keys of a two-names card")
    if any(not isinstance(v, str) or not v.strip() for q in (spec, *spec["rows"]) for k, v in q.items() if k not in ("rows", "crops")):
        raise ValueError("expected nonblank text")
    if any(len(r["crops"]) != 3 for r in spec["rows"]):
        raise ValueError("three crops a row: number, partner, type")


def marked(path, width, mark):
    """A crop at the width asked for. mark is the marked part of its width, two shares from 0 to 1, or None."""
    im = Image.open(path).convert("RGB")
    if mark:
        under = Image.new("RGB", im.size, "white")
        ImageDraw.Draw(under).rectangle((max(0, round(mark[0] * im.width) - 9), 9, min(im.width - 1, round(mark[1] * im.width) + 9), im.height - 10), fill=MARK)
        im = ImageChops.multiply(im, under)
    return im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS)


def render(spec, fonts, crops):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN):
        for px in sizes:
            try:
                return _Text(text, face(px), width, key, lines)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    y = write(largest(spec["name"], "name", serif, range(240, 169, -2), 1), MARGIN, MARGIN)
    y = write(largest(spec["measure"], "measure", sans, range(104, 83, -1), 1), MARGIN, y + 54, "body")
    foot = [(_Text(spec["principle"], sans(84, "bold"), SPAN, "principle", 1), "ink", 30), (_Text(spec["source"], sans(84), SPAN, "source", 2), "muted", 0)]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)

    gap = 28
    wide = (SPAN - 2 * gap) // 3
    names = next(p for p in range(270, 199, -2) if all(_Text(r["name"], serif(p), SIZE, "name of a partner").width <= SPAN - NAME for r in spec["rows"]))
    blocks = []
    for r in spec["rows"]:
        b = dict(amount=largest(r["amount"], "amount", serif, (196,), 1), amount_label=_Text(r["amount_label"], sans(100, "medium"), SPAN, "amount label"),
                 site_label=_Text(r["site_label"], sans(84), SITE - 100, "site label"), site=largest(r["site_words"], "site words", lambda px: sans(px, "bold"), range(112, 83, -1), 2, SITE - 100),
                 name_label=_Text(r["name_label"], sans(84), SPAN - NAME, "name label"), name=_Text(r["name"], serif(names), SPAN - NAME, "name of a partner"),
                 where=largest(r["where"], "where", sans, range(88, 83, -1), 1, SPAN - NAME), sheet=largest(r["sheet"], "sheet", sans, range(88, 83, -1), 1),
                 crops=[marked(Path(crops) / c["file"], wide, c["mark"]) for c in r["crops"]])
        b["slab"] = 48 + b["site_label"].height + 40 + b["site"].height + 48
        b["height"] = b["amount"].height + 44 + b["slab"] + 50 + b["sheet"].height + 26 + b["crops"][0].height
        blocks.append(b)
    free = low - y - sum(b["height"] for b in blocks)
    if free < 3 * 60:
        raise ValueError("shorten the text (the two rows do not fit)")
    space = min(free // 3, 150)
    y += (free - 3 * space) // 2
    for b in blocks:
        y += space
        top = y
        write(b["amount"], MARGIN, y)
        write(b["amount_label"], MARGIN + b["amount"].width + 34, y + b["amount"].first_baseline - b["amount_label"].first_baseline, "body")
        y = top + b["amount"].height + 44
        ops.append(("rect", (MARGIN, y, MARGIN + SITE - 1, y + b["slab"] - 1), SLAB))
        at = write(b["site_label"], MARGIN + 50, y + 48, "body")
        write(b["site"], MARGIN + 50, at + 40)
        ops.append(("arrow", (MARGIN + SITE + 36, y + b["slab"] // 2, MARGIN + NAME - 44), "accent"))
        inner = b["name_label"].height + 34 + b["name"].height + 34 + b["where"].height
        at = write(b["name_label"], MARGIN + NAME, y + (b["slab"] - inner) // 2, "body")
        at = write(b["name"], MARGIN + NAME, at + 34, "emphasis")
        write(b["where"], MARGIN + NAME, at + 34, "body")
        y = write(b["sheet"], MARGIN, y + b["slab"] + 50, "muted") + 26
        for k, im in enumerate(b["crops"]):
            ops.append(("paste", im, MARGIN + k * (wide + gap), y))
        y += b["crops"][0].height
    y = low
    for block, color, g in foot:
        y = write(block, MARGIN, y, color) + g

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        elif op[0] == "arrow":
            x0, mid, x1 = op[1]
            draw.rectangle((x0, mid - 7, x1 - 40, mid + 7), fill=STYLE[op[2]])
            draw.polygon([(x1 - 56, mid - 44), (x1, mid), (x1 - 56, mid + 44)], fill=STYLE[op[2]])
        elif op[0] == "paste":
            _, im, x, y = op
            image.paste(im, (x, y))
            draw.rectangle((x - 3, y - 3, x + im.width + 2, y + im.height + 2), outline="#b9b4a7", width=3)
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes

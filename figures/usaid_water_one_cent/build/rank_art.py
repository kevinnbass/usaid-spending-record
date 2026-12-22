"""Draw one part of a dollar against the rest of it, then the ranked list the part stands in, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px wide, as tall as its lines need and at most 1.25 times its width, and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

From the top: the measure; two halves, each with its name and its number; one bar of the whole dollar, the part in the accent, the rest in ink; the two notes;
a hairline; the heading; one line a label with its place, name, bar and value, the part in the accent; a hairline; one sum set apart; what is inside the part; the foot.
"""
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR, GAP = 4, 130
ROW, NAMES, VALUES = 86, 120, 170                                        # a row's height, where the names start, room for the values
GREY = "#bbb5a7"
TEXT = ("measure", "heading", "rest", "inside", "principle", "source")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"pair", "rows", "apart"} or any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected the exact keys of a ranked card")
    if len(spec["pair"]) != 2 or any(set(p) != {"label", "value", "usd", "note"} or p["usd"] <= 0 for p in spec["pair"]):
        raise ValueError("the part and the rest, both above zero")
    rows = spec["rows"]
    if any(set(r) != {"place", "label", "value", "usd", "plain", "mark"} for r in rows) or [r["place"] for r in rows] != [str(i) for i in range(1, len(rows) + 1)] or any(a["usd"] < b["usd"] for a, b in zip(rows, rows[1:])) or rows[-1]["usd"] <= 0:
        raise ValueError("the labels stand in the order of their sums")
    if [r["usd"] for r in rows if r["mark"]] != [spec["pair"][0]["usd"]]:
        raise ValueError("the marked label is the part above")
    if set(spec["apart"]) != {"label", "value", "usd", "note"}:
        raise ValueError("one sum set apart")


def render(spec, fonts):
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

    def rect(x, y, w, h, color):
        ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = write(largest(spec["measure"], "measure", sans, range(104, 83, -1), 1), MARGIN, 120, "body") + 70
    half = (SPAN - GAP) // 2
    heads = [largest(p["label"], "side", lambda px: sans(px, "bold"), range(116, 91, -1), 2, half) for p in spec["pair"]]
    size = next(px for px in range(330, 169, -2) if all(_Text(p["value"], serif(px), SIZE, "number").width <= half for p in spec["pair"]))
    numbers = [_Text(p["value"], serif(size), half, "number") for p in spec["pair"]]
    line = y + max(h.height for h in heads) + 50 + max(n.lines[0][3] for n in numbers)          # both numbers stand on one line
    for i, (h, n) in enumerate(zip(heads, numbers)):
        x, color = MARGIN + i * (half + GAP), ("emphasis", "ink")[i]
        write(h, x, y, color)
        write(n, x, line - n.first_baseline, color)
    y = line + 56
    part, rest = (p["usd"] for p in spec["pair"])
    cut = round(SPAN * part / (part + rest))
    rect(MARGIN, y, cut, 110, STYLE["accent"])
    rect(MARGIN + cut + 6, y, SPAN - cut - 6, 110, STYLE["ink"])
    y += 110 + 34
    y = max(write(_Text(p["note"], sans(84), half, "note", figures=True), MARGIN + i * (half + GAP), y, ("emphasis", "body")[i]) for i, p in enumerate(spec["pair"])) + 54
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y += HAIR + 46
    heading = _Text(spec["heading"], sans(84, "bold"), SPAN, "heading")
    other = _Text(spec["rest"], sans(72), SPAN, "rest", figures=True)
    write(heading, MARGIN, y)
    write(other, MARGIN + SPAN - other.width, y + heading.first_baseline - other.first_baseline, "muted")
    if heading.width + other.width + 60 > SPAN:
        raise ValueError("shorten the text (the heading runs into the rest)")
    y += heading.height + 30

    face, strong = sans(70), sans(70, "bold")
    names = [_Text(r["label"], strong if r["mark"] else face, SPAN, "label") for r in spec["rows"]]
    left = MARGIN + NAMES + max(n.width for n in names) + 44
    room, most = MARGIN + SPAN - VALUES - left, spec["rows"][0]["usd"]
    if room < 700:
        raise ValueError("shorten the text (the bars get too short)")
    dg = _Text("Dg", face, SPAN, "label")
    for r, name in zip(spec["rows"], names):
        base, color = y + (ROW - dg.height) // 2 + dg.first_baseline, "emphasis" if r["mark"] else "ink"
        number, value = _Text(r["place"], strong if r["mark"] else face, SPAN, "place", figures=True), _Text(r["value"], strong if r["mark"] else face, SPAN, "value", figures=True)
        write(number, MARGIN + 92 - number.width, base - number.first_baseline, "emphasis" if r["mark"] else "muted")
        write(name, MARGIN + NAMES, base - name.first_baseline, color)
        long = round(room * r["usd"] / most)
        rect(left, y + 14, long, ROW - 28, STYLE["accent"] if r["mark"] else GREY)
        if r["plain"]:
            said = _Text(r["plain"], sans(58), long - 40, "plain")
            write(said, left + 24, y + (ROW - said.height) // 2, "ink")
        write(value, MARGIN + SPAN - value.width, base - value.first_baseline, color)
        y += ROW
    y += 34
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y += HAIR + 44
    apart = spec["apart"]
    value, name = _Text(apart["value"], serif(150), SPAN, "apart"), _Text(apart["label"], sans(84, "bold"), SPAN, "apart")
    if name.width + value.width + 50 > SPAN:
        raise ValueError("shorten the text (the sum set apart)")
    write(value, MARGIN + SPAN - value.width, y + 10)
    y = max(write(_Text(apart["note"], sans(76), SPAN - value.width - 50, "apart note"), MARGIN, write(name, MARGIN, y) + 26, "body"), y + 10 + value.height) + 44
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y += HAIR + 40
    y = write(largest(spec["inside"], "inside", sans, (76, 74, 72), 2), MARGIN, y, "body") + 34
    y = write(largest(spec["principle"], "principle", lambda px: sans(px, "bold"), range(76, 67, -1), 2), MARGIN, y) + 30
    y = write(_Text(spec["source"], sans(76), SPAN, "source"), MARGIN, y, "body")
    height = y + 120
    if height > SIZE * 5 // 4:
        raise ValueError(f"shorten the text (the card gets too tall, {height})")

    image = Image.new("RGB", (SIZE, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes

"""Draw two sums side by side, then the whole they belong to as one bar with both of them marked in it, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px wide, as tall as its lines need and at most 1.25 times its width, and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

From the top: the measure; two halves with a line between them, each with its name, its sum, a bar (both on one scale from zero)
and a note; a hairline; the whole; its bar, the first sum in the accent, the second in ink, the rest in greys, each of the two with its
share over it; one line a part, with what is inside the first one under it, set in and held by a rule; the foot.
"""
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN, BAR = 3000, 130, 230
SPAN = SIZE - 2 * MARGIN
HAIR, LINE, GAP = 4, 6, 130
TONES = {"first": STYLE["accent"], "second": STYLE["ink"], "second 2": "#5b5853", "rest": "#a29c8e", "rest 2": "#bbb5a7", "rest 3": "#d8d3c6"}
TEXT = ("measure", "whole", "first_share", "second_share", "principle", "limits", "source")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"pair", "parts", "inside"} or any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected the exact keys of a costs card")
    if len(spec["pair"]) != 2 or any(set(p) != {"label", "value", "usd", "note"} for p in spec["pair"]) or not spec["pair"][0]["usd"] > spec["pair"][1]["usd"] > 0:
        raise ValueError("two sums, the larger one first")
    parts = spec["parts"]
    if [p["tone"] for p in parts] != [t for t in TONES if t in {p["tone"] for p in parts}] or any(set(p) != {"label", "value", "share", "usd", "tone"} or p["usd"] <= 0 for p in parts):
        raise ValueError("each part has a name, a sum, a share and its own tone, in the order of the tones")
    for name, side in zip(("first", "second"), spec["pair"]):
        if sum(p["usd"] for p in parts if p["tone"].split()[0] == name) != side["usd"]:
            raise ValueError("a sum is not the sum of its parts in the bar")
    if not spec["inside"] or any(set(i) != {"label", "value", "usd", "note"} or i["usd"] <= 0 for i in spec["inside"]) or sum(i["usd"] for i in spec["inside"]) > spec["pair"][0]["usd"]:
        raise ValueError("what is inside the first sum is a part of it")


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN, tracking=0):
        for px in sizes:
            try:
                return _Text(text, face(px), width, key, lines, tracking=tracking)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        if w > 0 and h > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = write(largest(spec["measure"], "measure", sans, range(104, 83, -1), 1), MARGIN, MARGIN, "body") + 84
    half, top = (SPAN - GAP) // 2, y
    heads = [largest(p["label"], "side", lambda px: sans(px, "bold"), range(116, 91, -1), 2, half) for p in spec["pair"]]
    size = next(px for px in range(260, 169, -2) if all(_Text(p["value"], serif(px), SIZE, "sum").width <= half for p in spec["pair"]))
    sums = [_Text(p["value"], serif(size), half, "sum") for p in spec["pair"]]
    under = top + max(h.height for h in heads) + 46
    bars, ends = under + max(q.height for q in sums) + 40, []                # both bars start at one height
    for i, p in enumerate(spec["pair"]):
        x, color = MARGIN + i * (half + GAP), ("emphasis", "ink")[i]
        write(heads[i], x, under - 46 - heads[i].height, color)              # both names stand right over their sums
        write(sums[i], x, under, color)
        rect(x, bars, round(half * p["usd"] / spec["pair"][0]["usd"]), 84, TONES[("first", "second")[i]])
        ends.append(write(_Text(p["note"], sans(84), half, "note", 3), x, bars + 84 + 38, "body"))
    y = max(ends)
    rect(SIZE // 2 - LINE // 2, top, LINE, y - top, STYLE["muted"])
    y += 60
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y = write(largest(spec["whole"], "whole", lambda px: sans(px, "bold"), range(112, 91, -1), 1), MARGIN, y + HAIR + 52) + 44

    parts, all_ = spec["parts"], sum(p["usd"] for p in spec["parts"])
    cuts, run = [0], 0
    for p in parts:
        run += p["usd"]
        cuts.append(round(SPAN * run / all_))
    for key, name, color in (("first_share", "first", "emphasis"), ("second_share", "second", "ink")):
        i = next(i for i, p in enumerate(parts) if p["tone"] == name)
        block = _Text(spec[key], sans(92, "bold"), SPAN, key)
        write(block, MARGIN + cuts[i], y, color)
    y += block.height + 24
    foot = [(_Text(spec["principle"], sans(84, "bold"), SPAN, "principle", 2), "ink", 36), (_Text(spec["limits"], sans(80), SPAN, "limits", 4), "body", 30), (_Text(spec["source"], sans(84), SPAN, "source", 1), "body", 0)]
    row, tall = 104, BAR
    for p, a, b in zip(parts, cuts, cuts[1:]):
        rect(MARGIN + a, y, b - a - (6 if b < SPAN else 0), tall, TONES[p["tone"]])
    y += tall + 36
    line = _Text("Dg", sans(84), SPAN, "part")
    share = max(_Text(p["share"], sans(84), SPAN, "share", figures=True).width for p in parts)
    for p in parts:
        base = y + (row - line.height) // 2 + line.first_baseline
        rect(MARGIN, y + (row - 60) // 2, 60, 60, TONES[p["tone"]])
        strong = "bold" if p["tone"].split()[0] in ("first", "second") else "regular"
        name, value, part = _Text(p["label"], sans(84, strong), SPAN, "part"), _Text(p["value"], sans(84, strong), SPAN, "part", figures=True), _Text(p["share"], sans(84), SPAN, "share", figures=True)
        write(name, MARGIN + 92, base - name.first_baseline, "emphasis" if p["tone"] == "first" else "ink")
        x = MARGIN + SPAN - share - 70 - value.width
        if x < MARGIN + 92 + name.width + 40:
            raise ValueError("shorten the text (a part's name runs into its sum)")
        write(value, x, base - value.first_baseline, "emphasis" if p["tone"] == "first" else "ink")
        write(part, MARGIN + SPAN - part.width, base - part.first_baseline, "body")
        y += row
        if p["tone"] != "first":
            continue
        start = y                                                            # what is inside the first sum: no swatch and no share, it is no part of the bar by itself
        for i in spec["inside"]:
            base = y + (row - line.height) // 2 + line.first_baseline
            name, value = _Text(i["label"], sans(80), SPAN, "inside"), _Text(i["value"], sans(80), SPAN, "inside", figures=True)
            write(name, MARGIN + 132, base - name.first_baseline, "ink")
            x = MARGIN + SPAN - share - 70 - value.width
            if x < MARGIN + 132 + name.width + 40:
                raise ValueError("shorten the text (a line runs into its sum)")
            write(value, x, base - value.first_baseline, "ink")
            y += row - 8
            if i["note"]:
                y = write(_Text(i["note"], sans(66), SPAN - 132, "inside note", 1), MARGIN + 132, y + 2, "body") + 14
        rect(MARGIN + 92, start + 8, LINE, y - start - 12, TONES["first"])
        y += 10
    y += 54
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap
    height = y + MARGIN
    if height > SIZE * 5 // 4:
        raise ValueError("shorten the text (the card gets too tall)")

    image = Image.new("RGB", (SIZE, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes

"""Draw two sums side by side, then the whole they belong to as one bar in its parts, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

From the top: the measure; two halves with a line between them, each with its name, its sum, a bar (both on one scale from zero)
and a note; a hairline; the whole; a bracket over the parts of the first group and one over the parts that are neither; the bar of the whole; one line a part; the foot.
"""
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR, LINE, GAP, BRACKET, TICK = 4, 6, 130, 8, 30
TONES = {"first": STYLE["accent"], "first 2": "#dc9a81", "first 3": "#edc8ba", "second": STYLE["ink"], "neither": "#a29c8e", "neither 2": "#d0cabc"}
TEXT = ("measure", "whole", "bracket", "bracket_2", "principle", "limits", "source")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"pair", "parts"} or any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected the exact keys of a parts card")
    if len(spec["pair"]) != 2 or any(set(p) != {"label", "value", "usd", "note"} for p in spec["pair"]) or not spec["pair"][0]["usd"] > spec["pair"][1]["usd"] > 0:
        raise ValueError("two sums, the larger one first")
    parts = spec["parts"]
    if [p["tone"] for p in parts] != list(dict.fromkeys(p["tone"] for p in parts)) or any(set(p) != {"label", "value", "share", "usd", "tone"} or p["tone"] not in TONES or p["usd"] <= 0 for p in parts):
        raise ValueError("each part has a name, a sum, a share and its own tone")
    if (parts[0]["usd"], next(p["usd"] for p in parts if p["tone"] == "second")) != tuple(p["usd"] for p in spec["pair"]):
        raise ValueError("the two sums are not the parts of the same colour")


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
    heads = [largest(p["label"].upper(), "side", lambda px: sans(px, "bold"), range(100, 83, -1), 1, half, tracking=4) for p in spec["pair"]]
    size = next(px for px in range(260, 169, -2) if all(_Text(p["value"], serif(px), SIZE, "sum").width <= half for p in spec["pair"]))
    sums = [_Text(p["value"], serif(size), half, "sum") for p in spec["pair"]]
    under = top + max(h.height for h in heads) + 46
    bars, ends = under + max(q.height for q in sums) + 40, []                # both bars start at one height
    for i, p in enumerate(spec["pair"]):
        x, color = MARGIN + i * (half + GAP), ("emphasis", "ink")[i]
        write(heads[i], x, top, color)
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
    span = lambda name: [i for i, p in enumerate(parts) if p["tone"].split()[0] == name]
    if any(q != list(range(q[0], q[-1] + 1)) for q in map(span, ("first", "neither"))) or parts[-1]["tone"] != "second":
        raise ValueError("the parts of a bracket stand side by side, the second sum stands last")
    over = []
    for key, name, color, words in (("bracket", "first", "accent", "emphasis"), ("bracket_2", "neither", "muted", "body")):
        q = span(name)
        left, right = cuts[q[0]], cuts[q[-1] + 1] - 6
        over.append((_Text(spec[key], sans(84, "bold"), (cuts[q[-1] + 1] if name == "first" else SPAN) - left - 20, key, 2), left, right, color, words))
    base = y + max(o[0].height for o in over)
    for block, left, right, color, words in over:
        write(block, MARGIN + left, base - block.height, words)
        rect(MARGIN + left, base + 24, right - left, BRACKET, STYLE[color])
        rect(MARGIN + left, base + 24, BRACKET, TICK, STYLE[color])
        rect(MARGIN + right - BRACKET, base + 24, BRACKET, TICK, STYLE[color])
    y = base + 24
    y += TICK + 14
    foot = [(_Text(spec["principle"], sans(84, "bold"), SPAN, "principle", 2), "ink", 36), (_Text(spec["limits"], sans(84), SPAN, "limits", 2), "body", 36), (_Text(spec["source"], sans(84), SPAN, "source", 1), "muted", 0)]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)
    row = 104
    tall = low - 54 - row * len(parts) - 36 - y
    if tall < 120:
        raise ValueError("shorten the text (the bar of the whole gets too thin)")
    tall = min(tall, 260)
    for p, a, b in zip(parts, cuts, cuts[1:]):
        rect(MARGIN + a, y, b - a - (6 if b < SPAN else 0), tall, TONES[p["tone"]])
    y += tall + 36
    line = _Text("Dg", sans(84), SPAN, "part")
    share = max(_Text(p["share"], sans(84), SPAN, "share", figures=True).width for p in parts)
    for p in parts:
        base = y + (row - line.height) // 2 + line.first_baseline
        rect(MARGIN, y + (row - 60) // 2, 60, 60, TONES[p["tone"]])
        strong = "bold" if p["tone"] in ("first", "second") else "regular"
        name, value, part = _Text(p["label"], sans(84, strong), SPAN, "part"), _Text(p["value"], sans(84, strong), SPAN, "part", figures=True), _Text(p["share"], sans(84), SPAN, "share", figures=True)
        write(name, MARGIN + 92, base - name.first_baseline, "emphasis" if p["tone"] == "first" else "ink")
        x = MARGIN + SPAN - share - 70 - value.width
        if x < MARGIN + 92 + name.width + 40:
            raise ValueError("shorten the text (a part's name runs into its sum)")
        write(value, x, base - value.first_baseline, "emphasis" if p["tone"] == "first" else "ink")
        write(part, MARGIN + SPAN - part.width, base - part.first_baseline, "body")
        y += row
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes

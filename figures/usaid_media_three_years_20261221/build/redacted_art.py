"""Draw one bar a year, each split into a black part and a grey part, with the last years marked, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

From the top: the headline and its measure; the bars on one scale from zero, the black part at the
bottom; over the marked years a bracket in the accent under its own words, and beside them their two figures, the whole in the accent and
the black part in ink; the key at the left; the axis with some of its years; one line on a place; the foot.
"""
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
AXIS, BRACKET, TICK, WORD = 6, 10, 40, 530
GREY = "#b9b4a7"
TEXT = ("name", "measure", "span_label", "whole", "whole_label", "black", "black_label", "key_black", "key_grey", "marked_years", "place", "principle", "source")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"bars", "marked", "ticks"}:
        raise ValueError("expected the exact keys of a split-bar card")
    if any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected nonblank text")
    bars = spec["bars"]
    if not isinstance(bars, list) or not 12 <= len(bars) <= 26 or any(set(b) != {"year", "all", "black"} or not all(type(v) is int for v in b.values()) for b in bars):
        raise ValueError("each bar holds a year, its whole and its black part as whole numbers")
    if any(b["year"] != a["year"] + 1 for a, b in zip(bars, bars[1:])):
        raise ValueError("the years must follow each other")
    if any(not 0 <= b["black"] <= b["all"] for b in bars):
        raise ValueError("a black part is larger than its bar")
    years = [b["year"] for b in bars]
    if not isinstance(spec["marked"], int) or not 2 <= spec["marked"] <= 6 or not set(spec["ticks"]) <= set(years[:-spec["marked"]]):
        raise ValueError("the marked years are the last ones, the ticks stand before them")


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

    y = write(largest(spec["name"], "name", serif, range(240, 179, -2), 1), MARGIN, MARGIN)
    y = write(largest(spec["measure"], "measure", sans, range(104, 83, -1), 1), MARGIN, y + 58, "body")
    over = largest(spec["span_label"], "span label", lambda px: sans(px, "bold"), range(104, 87, -1), 1)

    foot = [(_Text(spec["principle"], sans(84, "bold"), SPAN, "principle", 1), "ink", 32), (_Text(spec["source"], sans(84), SPAN, "source", 2), "muted", 0)]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)
    place = largest(spec["place"], "place", lambda px: sans(px, "bold"), range(112, 87, -1), 1)
    tick = _Text("2001", sans(84), SPAN, "tick").height
    base = low - 58 - place.height - 60 - tick - 26 - AXIS
    top = y + 110 + over.height + 34 + BRACKET + TICK + 24
    if base - top < 900:
        raise ValueError("shorten the text (the bars get too low)")

    bars, n = spec["bars"], spec["marked"]
    pitch, most = SPAN / len(bars), max(b["all"] for b in bars)
    width = int(pitch * .76)
    left = [MARGIN + round(pitch * i) + (int(pitch) - width) // 2 for i in range(len(bars))]
    high = lambda v: round((base - top) * v / most)
    for x, b in zip(left, bars):
        rect(x, base - high(b["all"]), width, high(b["all"]) - high(b["black"]), "grey")
        rect(x, base - high(b["black"]), width, high(b["black"]), "ink")
        if b["year"] in spec["ticks"]:
            t = _Text(str(b["year"]), sans(84), SPAN, "tick")
            write(t, max(MARGIN, x + width // 2 - t.width // 2), base + AXIS + 26, "body")
    rect(MARGIN, base, SPAN, AXIS, "body")
    x0, x1 = left[-n], left[-1] + width
    roof = top - 24 - TICK - BRACKET
    write(over, MARGIN + SPAN - over.width, roof - 34 - over.height, "emphasis")
    rect(x0, roof, x1 - x0, BRACKET, "accent")
    rect(x0, roof, BRACKET, TICK + BRACKET, "accent")
    rect(x1 - BRACKET, roof, BRACKET, TICK + BRACKET, "accent")
    t = _Text(spec["marked_years"], sans(84, "bold"), SPAN, "marked years")
    write(t, min((x0 + x1) // 2 - t.width // 2, MARGIN + SPAN - t.width), base + AXIS + 26, "emphasis")

    right, y, start = x0 - 56, roof + 10, SIZE
    for figure, words, color in ((spec["whole"], spec["whole_label"], "emphasis"), (spec["black"], spec["black_label"], "ink")):
        big, small = _Text(figure, serif(196), SPAN, "figure"), _Text(words, sans(100, "medium"), SPAN // 2, "figure label")
        x = right - WORD - 34 - big.width                                    # both figures end at one line, the words follow
        write(big, x, y, color)
        write(small, right - WORD, y + big.first_baseline - small.first_baseline, color)
        y, start = y + big.height + 44, min(start, x)
        if small.width > WORD:
            raise ValueError("shorten the text (a figure's word is too wide)")
    under = [b["all"] for x, b in zip(left[:-n], bars[:-n]) if x + width > start]
    if y - 44 > base - high(max(under)) - 24:
        raise ValueError("shorten the text (the figures run into the bars)")
    y += 16                                                                  # the key stands under the figures, over the low early bars
    for color, words in (("ink", spec["key_black"]), ("grey", spec["key_grey"])):
        t = _Text(words, sans(88), SPAN // 2, "key", 2)
        rect(MARGIN, y, 76, 76, color)
        write(t, MARGIN + 108, y + (76 - _Text(words.splitlines()[0], sans(88), SPAN, "key").height) // 2, "body")
        y += max(76, t.height) + 40
        if y - 40 > base - high(max(b["all"] for x, b in zip(left, bars) if x < MARGIN + 108 + t.width)) - 24:
            raise ValueError("shorten the text (the key runs into the bars)")
    write(place, MARGIN, low - 58 - place.height)
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=GREY if op[2] == "grey" else STYLE[op[2]])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes

"""Draw a card from a list of blocks, in the look of the money cards.

render(blocks, fonts, pictures) returns an RGB image 3000 px wide, as tall as its blocks need and at most 1.25 times its width, and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

Blocks, from the top:
  text     one paragraph
  pair     two names, two numbers, and under each a bar on one scale (or none) and a note
  bars     one line a bar on one scale: name, bar, value. The tone "open" is an outline with stripes and no right end: a forecast
  rows     one line a name with its value
  lone     one name and its value, with a bar on the scale of the pair above and a note beside it
  picture  the source's own pixels, with a tint over the marked words, and where they stand
  years    two thin bars a year on one scale, one year in the strong colours
  rule     a hairline

A card shorter than a square gets the missing height spread between its blocks.
"""
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN, GAP = 3000, 130, 130
SPAN, HALF = SIZE - 2 * MARGIN, (SIZE - 2 * MARGIN - GAP) // 2
TONES = {"accent": STYLE["accent"], "accent 2": "#e3b09c", "ink": STYLE["ink"], "grey": "#a29c8e", "pale": "#d8d3c6"}
TINT = (246, 206, 186)
KEYS = {"text": {"text", "face", "weight", "color", "sizes", "lines"}, "pair": {"sides", "bars"}, "bars": {"rows", "full"}, "rows": {"rows"},
        "lone": {"label", "value", "usd", "full", "tone", "note"}, "picture": {"file", "marks", "words", "where"}, "years": {"years", "strong", "names", "height"}, "rule": set()}


def check(blocks):
    for b in blocks:
        if b.get("kind") not in KEYS or set(b) != KEYS[b["kind"]] | {"kind", "after"}:
            raise ValueError(f"unknown block or keys: {sorted(b)}")
        if b["kind"] == "pair":
            if len(b["sides"]) != 2 or any(set(s) != {"label", "value", "color", "note", "parts"} for s in b["sides"]):
                raise ValueError("a pair has two sides")
        if b["kind"] == "bars" and any(set(r) != {"label", "value", "usd", "tone", "strong"} or r["usd"] <= 0 or r["usd"] > b["full"] for r in b["rows"]):
            raise ValueError("a bar has a name, a value, a sum above zero and inside the scale, and a tone")
        if b["kind"] == "rows" and any(set(r) != {"label", "value", "mark", "note"} for r in b["rows"]):
            raise ValueError("a row has a name, a value, a mark and a note")


def marked(data, marks, width):
    """The page's own pixels at the width asked for, a tint under the marked words."""
    im = Image.open(BytesIO(data)).convert("RGB")
    under = Image.new("RGB", im.size, "white")
    for box in marks:
        ImageDraw.Draw(under).rectangle(box, fill=TINT)
    im = ImageChops.multiply(im, under)
    return im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS)


def render(blocks, fonts, pictures=None):
    check(blocks)
    font = _fonts(Path(fonts))
    ops, height = layout(blocks, font, pictures, 0)
    if height < SIZE:
        ops, height = layout(blocks, font, pictures, (SIZE - height) // (len(blocks) - 1))
    if height > SIZE * 5 // 4:
        raise ValueError(f"shorten the text (the card gets too tall, {height})")
    return paint(ops, max(height, SIZE))


def layout(blocks, font, pictures, more):
    ops = []
    face = lambda kind, px, weight="regular": font("serif", px, STYLE["display_weight"]) if kind == "serif" else font("sans", px, STYLE[weight])

    def largest(text, key, get, sizes, lines, width=SPAN):
        for px in range(sizes[0], sizes[1] - 1, -1):
            try:
                return _Text(text, get(px), width, key, lines)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = 125
    for b in blocks:
        kind = b["kind"]
        if kind == "rule":
            rect(MARGIN, y, SPAN, 4, STYLE["line"])
            y += 4
        elif kind == "text":
            y = write(largest(b["text"], "text", lambda px: face(b["face"], px, b["weight"]), b["sizes"], b["lines"]), MARGIN, y, b["color"])
        elif kind == "pair":
            sides = b["sides"]
            heads = [largest(s["label"], "side", lambda px: face("sans", px, "bold"), (116, 92), 2, HALF) for s in sides]
            size = next(px for px in range(300, 169, -2) if all(_Text(s["value"], face("serif", px), SIZE, "number").width <= HALF for s in sides))
            numbers = [_Text(s["value"], face("serif", size), HALF, "number") for s in sides]
            foot, line = max(h.lines[-1][3] for h in heads), max(n.lines[0][3] for n in numbers)       # both names stand on one line, both numbers on another
            base, ends = y + foot + 76 + line, []
            full = max(sum(p["usd"] for p in s["parts"]) for s in sides) if b["bars"] else 0
            for i, (s, h, n) in enumerate(zip(sides, heads, numbers)):
                x = MARGIN + i * (HALF + GAP)
                write(h, x, y + foot - h.lines[-1][3], s["color"])
                write(n, x, base - n.first_baseline, s["color"])
                under = base + 56
                if b["bars"]:
                    run = 0
                    for p in s["parts"]:
                        a, z = round(HALF * run / full), round(HALF * (run + p["usd"]) / full)
                        rect(x + a, under, z - a - (6 if p is not s["parts"][-1] else 0), 96, TONES[p["tone"]])
                        run += p["usd"]
                    under += 96 + 36
                ends.append(write(largest(s["note"], "note", lambda px: face("sans", px), (80, 76), 3, HALF), x, under, "body") if s["note"] else under - 36)
            y = max(ends)
        elif kind == "bars":
            names = [_Text(r["label"], face("sans", 80, "bold" if r["strong"] else "regular"), SPAN, "label") for r in b["rows"]]
            values = [_Text(r["value"], face("sans", 80, "bold" if r["strong"] else "regular"), SPAN, "value", figures=True) for r in b["rows"]]
            left = MARGIN + max(n.width for n in names) + 50
            room, dg = MARGIN + SPAN - max(v.width for v in values) - 40 - left, _Text("Dg", face("sans", 80), SPAN, "label")
            if room < 900:
                raise ValueError("shorten the text (the bars get too short)")
            for r, name, value in zip(b["rows"], names, values):
                line, color, long = y + (120 - dg.height) // 2 + dg.first_baseline, "emphasis" if r["tone"] == "accent" else "ink", round(room * r["usd"] / b["full"])
                write(name, MARGIN, line - name.first_baseline, color)
                if r["tone"] == "open":
                    ops.append(("open", (left, y + 14, left + long - 1, y + 105), STYLE["ink"]))
                else:
                    rect(left, y + 14, long, 92, TONES[r["tone"]])
                write(value, MARGIN + SPAN - value.width, line - value.first_baseline, color)
                y += 120
        elif kind == "rows":
            dg = _Text("Dg", face("sans", 76), SPAN, "row")
            for r in b["rows"]:
                weight = "bold" if r["mark"] else "regular"
                line, name, value = y + (92 - dg.height) // 2 + dg.first_baseline, _Text(r["label"], face("sans", 76, weight), SPAN, "row"), _Text(r["value"], face("sans", 76, weight), SPAN, "row", figures=True)
                write(name, MARGIN, line - name.first_baseline, "emphasis" if r["mark"] else "ink")
                right = MARGIN + name.width
                if r["note"]:
                    said = _Text(r["note"], face("sans", 76), SPAN, "row note")
                    write(said, right + 26, line - said.first_baseline, "body")
                    right += 26 + said.width
                if right + 60 > MARGIN + SPAN - value.width:
                    raise ValueError("shorten the text (a name runs into its value)")
                write(value, MARGIN + SPAN - value.width, line - value.first_baseline, "emphasis" if r["mark"] else "ink")
                y += 92
        elif kind == "lone":
            name, value = _Text(b["label"], face("sans", 84, "bold"), SPAN, "lone"), _Text(b["value"], face("serif", 150), SPAN, "lone")
            if name.width + value.width + 60 > SPAN:
                raise ValueError("shorten the text (the lone sum)")
            low = y + value.height
            write(value, MARGIN + SPAN - value.width, y)
            write(name, MARGIN, y + value.first_baseline - name.first_baseline)
            long = round(HALF * b["usd"] / b["full"])
            rect(MARGIN, low + 40, long, 96, TONES[b["tone"]])
            said = largest(b["note"], "lone note", lambda px: face("sans", px), (80, 74), 1, SPAN - long - 50)
            write(said, MARGIN + long + 50, low + 40 + (96 - said.height) // 2, "body")
            y = low + 40 + 96
        elif kind == "years":
            most, wide, deep = max(max(v) for v in b["years"].values()), SPAN / len(b["years"]), b["height"]
            x = MARGIN
            for name, tone in zip(b["names"], ("accent", "ink")):
                rect(x, y + 4, 56, 56, TONES[tone])
                said = _Text(name, face("sans", 72), SPAN, "years")
                write(said, x + 78, y + 8, "body")
                x += 78 + said.width + 90
            low = y + 100 + deep
            for i, (year, pair) in enumerate(b["years"].items()):
                a, thin = MARGIN + round(i * wide), round(wide * .38)
                for j, (v, tone) in enumerate(zip(pair, ("accent", "ink") if year == b["strong"] else ("accent 2", "grey"))):
                    tall = max(1, round(deep * v / most))
                    rect(a + j * (thin + 3), low - tall, thin, tall, TONES[tone])
                if year == b["strong"] or year in ("2001", "2005", "2010", "2015", "2020"):
                    said = _Text(year, face("sans", 66, "bold" if year == b["strong"] else "regular"), SPAN, "year", figures=True)
                    write(said, min(max(MARGIN, a + thin - said.width // 2), MARGIN + SPAN - said.width), low + 22, "emphasis" if year == b["strong"] else "body")
            rect(MARGIN, low, SPAN, 4, STYLE["muted"])
            y = low + 22 + _Text("2", face("sans", 66), SPAN, "year").height
        elif kind == "picture":
            y = write(_Text(b["where"], face("sans", 76), SPAN, "where"), MARGIN, y, "body") + 34
            im = marked(pictures[b["file"]], b["marks"], SPAN - 8)
            rect(MARGIN, y, SPAN, im.height + 8, TONES["pale"])
            ops.append(("paste", im, MARGIN + 4, y + 4))
            y += im.height + 8
        y += b["after"] + more
    return ops, y - blocks[-1]["after"] - more + 125


def paint(ops, height):
    image = Image.new("RGB", (SIZE, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        elif op[0] == "paste":
            image.paste(op[1], op[2:])
        elif op[0] == "open":
            (l, t, r, z), color = op[1:]
            cut = Image.new("RGB", (r - l + 1, z - t + 1), STYLE["paper"])
            pen = ImageDraw.Draw(cut)
            for x in range(-cut.height, cut.width, 34):
                pen.line((x, cut.height, x + cut.height, 0), fill="#e3b09c", width=6)
            pen.line((cut.width, 2, 2, 2, 2, cut.height - 3, cut.width, cut.height - 3), fill=STYLE["emphasis"], width=6)
            image.paste(cut, (l, t))
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes

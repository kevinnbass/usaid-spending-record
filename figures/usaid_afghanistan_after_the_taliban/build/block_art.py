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
  eras     one bar a year on one scale, a line at one day, the years before it in ink and after it in the accent, the year of that day in two halves
  months   one column a month on one scale, a line at each of one or two days, and what happened on that day beside its line
  duel     two names over two numbers with a line between them, then one bar each on one scale from one starting line
  wall     one brick a day: five rows of 73 a year, filled when the day counts and open when it does not, with one or two days named under it.
           365 is 5 times 73, so every full year has a straight edge; December 31 of a leap year stands out by one brick
  aside    the source's own pixels on the left, a bold sentence and the source on the right
  split    one column a year on one scale, each in two parts, a line before one year with its words, the years before it in muted and after it in full colours,
           two keys above and one sentence to the right, beside the last columns
  parted   one wide bar for a whole sum, cut into two parts true to their sums, over each part its value, under it what it is
  rule     a hairline

A card shorter than a square gets the missing height spread between its blocks.
"""
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN, GAP = 3000, 130, 130
SPAN, HALF = SIZE - 2 * MARGIN, (SIZE - 2 * MARGIN - GAP) // 2
TONES = {"accent": STYLE["accent"], "accent 2": "#e3b09c", "ink": STYLE["ink"], "grey": "#a29c8e", "pale": "#d8d3c6"}
TINT = (246, 206, 186)
KEYS = {"text": {"text", "face", "weight", "color", "sizes", "lines"}, "pair": {"sides", "bars", "size"}, "bars": {"rows", "full"}, "rows": {"rows"},
        "lone": {"label", "value", "usd", "full", "tone", "note"}, "picture": {"file", "marks", "words", "where"}, "years": {"years", "strong", "names", "height"}, "eras": {"years", "year", "halves", "line", "marks", "ticks", "height"}, "months": {"months", "events", "marks", "ticks", "height"}, "duel": {"sides", "size", "bar"}, "wall": {"start", "days", "named"}, "aside": {"file", "marks", "words", "where", "small"}, "split": {"years", "line", "keys", "marks", "ticks", "beside", "height"}, "parted": {"parts", "high"}, "rule": set()}


def check(blocks):
    for b in blocks:
        if b.get("kind") not in KEYS or set(b) != KEYS[b["kind"]] | {"kind", "after"}:
            raise ValueError(f"unknown block or keys: {sorted(b)}")
        if b["kind"] == "pair":
            if len(b["sides"]) != 2 or any(set(s) != {"label", "value", "color", "note", "parts"} for s in b["sides"]):
                raise ValueError("a pair has two sides")
        if b["kind"] == "duel" and (len(b["sides"]) != 2 or any(set(s) != {"label", "value", "usd", "color", "tone"} or s["usd"] <= 0 for s in b["sides"])):
            raise ValueError("a duel has two sides, each with a name, a value, a sum above zero, a color and a tone")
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
            size = next(px for px in range(b["size"], 169, -2) if all(_Text(s["value"], face("serif", px), SIZE, "number").width <= HALF for s in sides))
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
        elif kind == "duel":
            sides, gap = b["sides"], 200
            half = (SPAN - gap) // 2
            names = [_Text(s["label"].upper(), face("sans", 150, "bold"), half, "name", tracking=10) for s in sides]
            size = next((px for px in range(b["size"], 199, -2) if all(_Text(s["value"], face("serif", px), SIZE, "number").width <= half for s in sides)), None)
            if size is None:
                raise ValueError("shorten the text (the two numbers get too small)")
            numbers = [_Text(s["value"], face("serif", size), half, "number") for s in sides]
            top, line = y, y + max(n.height for n in names) + 90 + max(n.first_baseline for n in numbers)
            for i, (s, h, n) in enumerate(zip(sides, names, numbers)):
                middle = MARGIN + i * (half + gap) + half // 2
                write(h, middle - h.width // 2, y, s["color"])
                write(n, middle - n.width // 2, line - n.first_baseline, s["color"])
            y = max(line - n.first_baseline + n.height for n in numbers)
            rect(SIZE // 2 - 3, top, 6, y - top, STYLE["muted"])
            y += 110
            tags, full = [_Text(s["label"], face("sans", 104, "bold"), SPAN, "label") for s in sides], max(s["usd"] for s in sides)
            left = MARGIN + max(n.width for n in tags) + 56
            for i, (s, tag) in enumerate(zip(sides, tags)):
                at = y + i * (b["bar"] + 48)
                rect(left, at, max(8, round((MARGIN + SPAN - left) * s["usd"] / full)), b["bar"], TONES[s["tone"]])
                write(tag, MARGIN, at + b["bar"] // 2 - round(tag.first_baseline * .52), s["color"])
            rect(left - 6, y - 16, 6, 2 * b["bar"] + 48 + 32, STYLE["muted"])
            y += 2 * b["bar"] + 48 + 16
        elif kind == "wall":
            first, tag, high = date.fromisoformat(b["start"]), 200, 25
            slot, cells = (SPAN - tag) / 74, {}
            days = [(first + timedelta(i), c == "1") for i, c in enumerate(b["days"])]
            for year in range(days[0][0].year, days[-1][0].year + 1):
                place = {d: divmod(min((d - date(year, 1, 1)).days, 364), 73) for d, _ in days if d.year == year}
                if date(year, 12, 31) in place and (date(year, 12, 31) - date(year, 1, 1)).days == 365:
                    place[date(year, 12, 31)] = (4, 73)
                rows = sorted({q for q, _ in place.values()})
                for d, on in (x for x in days if x[0].year == year):
                    q, n = place[d]
                    x, z, top = MARGIN + tag + round(n * slot), MARGIN + tag + round((n + 1) * slot) - 4, y + rows.index(q) * (high + 4)
                    cells[d] = (x, top, z)
                    rect(x, top, z - x, high, TONES["accent"] if on else STYLE["ink"])
                    if not on:
                        rect(x + 4, top + 4, z - x - 8, high - 8, STYLE["paper"])
                said = _Text(str(year), face("sans", 66, "bold"), SPAN, "year", figures=True)
                write(said, MARGIN, y + (len(rows) * (high + 4) - 4 - said.height) // 2, "body")
                y += len(rows) * (high + 4) + 14
            low, marks = y - 14, []
            for day, words, side in b["named"]:                                    # a line from the day down to its words, one row for all
                x, top, z = cells.get(date.fromisoformat(day)) or (lambda c: (c[2] + 4, c[1], 2 * c[2] + 4 - c[0]))(cells[max(cells)])
                middle = (x + z) // 2
                marks.append((words, side, top, middle, (middle - MARGIN if side == "left" else MARGIN + SPAN - middle) - 28))
            size = next((px for px in range(84, 69, -1) if all(face("sans", px, "bold").getlength(m[0]) <= m[4] - 6 for m in marks)), None)
            if size is None:
                raise ValueError("shorten the text (a named day)")
            said = [_Text(m[0], face("sans", size, "bold"), m[4], "named day") for m in marks]
            line = low + 34 + max(s.first_baseline for s in said)
            for s, (words, side, top, middle, room) in zip(said, marks):
                rect(middle - 3, top + high, 6, line - top - high, STYLE["ink"])
                write(s, middle - 28 - s.width if side == "left" else middle + 28, line - s.first_baseline)
            y = max(line - s.first_baseline + s.height for s in said)
        elif kind == "parted":
            total, x = sum(q["usd"] for q in b["parts"]), MARGIN
            edge = [0] + [round(SPAN * sum(q["usd"] for q in b["parts"][:n + 1]) / total) for n in range(len(b["parts"]))]
            heads = [largest(q["value"], "part value", lambda px: face("serif", px), (190, 120), 1, edge[n + 1] - edge[n] - 30) for n, q in enumerate(b["parts"])]
            size = min(h.face.size for h in heads)
            heads = [_Text(q["value"], face("serif", size), SPAN, "part value") for q in b["parts"]]
            foots = [largest(q["label"], "part label", lambda px: face("sans", px, "bold"), (88, 72), 2, edge[n + 1] - edge[n] - 30) for n, q in enumerate(b["parts"])]
            line = y + max(h.first_baseline for h in heads)
            for n, (q, h, f) in enumerate(zip(b["parts"], heads, foots)):
                x, z = MARGIN + edge[n], MARGIN + edge[n + 1] - (8 if n + 1 < len(b["parts"]) else 0)
                write(h, x, line - h.first_baseline, q["color"])
                rect(x, line + 60, z - x, b["high"], TONES[q["tone"]])
                write(f, x, line + 60 + b["high"] + 40, q["color"])
            y = line + 60 + b["high"] + 40 + max(f.height for f in foots)
        elif kind == "split":
            years, wide, deep, (cut, words) = b["years"], 1960, b["height"], b["line"]
            x = MARGIN
            for name, tones in zip(b["keys"], (("pale", "accent"), ("grey", "ink"))):   # muted before the line, full colour after it
                for tone in tones:
                    rect(x, y + 4, 56, 56, TONES[tone])
                    x += 56
                said = _Text(name, face("sans", 74), SPAN, "key")
                x += 22
                write(said, x, y + 6, "body")
                x += said.width + 90
            top, slot, most = y + 130, (wide - 44) / len(years), max(a + c for a, c in years.values())
            low = top + 100 + deep
            for i, (year, (named, barred)) in enumerate(years.items()):
                after = year >= cut
                a, z = MARGIN + round(i * slot) + 5 + 44 * after, MARGIN + round((i + 1) * slot) - 5 + 44 * after
                black, all_ = round(deep * barred / most), round(deep * (named + barred) / most)
                if black:
                    rect(a, low - black, z - a, black, TONES["ink" if after else "grey"])
                if all_ > black:
                    rect(a, low - all_, z - a, all_ - black, TONES["accent" if after else "pale"])
                for said, line in ((b["marks"].get(year), low - all_ - 22), (b["ticks"].get(year), None)):
                    if said:
                        said = _Text(said, face("sans", 66, "bold" if after else "regular"), SPAN, "year", figures=True)
                        write(said, min(max(MARGIN, (a + z) // 2 - said.width // 2), MARGIN + SPAN - said.width), line - said.height if line else low + 22, ("emphasis" if after else "body") if line else ("ink" if after else "body"))
            at = MARGIN + round(list(years).index(cut) * slot) + 22
            rect(at - 3, top, 7, low - top, STYLE["ink"])
            for n, said in enumerate(words):
                said = _Text(said, face("sans", 72, "bold" if n == 0 else "regular"), wide, "line")
                write(said, at - 34 - said.width, top + n * 92 + 54 - said.first_baseline)
            rect(MARGIN, low, wide, 4, STYLE["muted"])
            said = largest(b["beside"], "beside", lambda px: face("sans", px, "bold"), (100, 84), 7, SPAN - wide - 60)
            if said.height > low - top:
                raise ValueError("shorten the text (beside the columns)")
            write(said, MARGIN + wide + 60, low - said.height - 10)
            y = low + 22 + _Text("2", face("sans", 66), SPAN, "year").height
        elif kind == "aside":
            wide = 1330
            im = marked(pictures[b["file"]], b["marks"], wide - 8)
            rect(MARGIN, y, wide, im.height + 8, TONES["pale"])
            ops.append(("paste", im, MARGIN + 4, y + 4))
            said = largest(b["where"], "aside", lambda px: face("sans", px, "bold"), (96, 80), 3, SPAN - wide - 60)
            small = largest(b["small"], "aside source", lambda px: face("sans", px), (66, 58), 1, SPAN - wide - 60)
            tall = said.height + 34 + small.height
            at = write(said, MARGIN + wide + 60, y + max(0, (im.height + 8 - tall) // 2))
            write(small, MARGIN + wide + 60, at + 34, "body")
            y += max(im.height + 8, tall)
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
        elif kind == "eras":
            years, most, slot, deep = b["years"], max(b["years"].values()), SPAN / len(b["years"]), b["height"]
            label = [_Text(t, face("sans", 84, "bold"), SPAN, "line") for t in b["line"].split("\n")]         # stands left of the line, where the columns are low
            top, low = y, y + 110 + deep
            for i, (year, v) in enumerate(years.items()):
                a, z = MARGIN + round(i * slot) + 9, MARGIN + round((i + 1) * slot) - 9
                late, mid = int(year) > int(b["year"]), (a + z) // 2
                if year == b["year"]:                                          # half a year on each side of the line
                    for v_, l, r, tone in ((b["halves"][0], a, mid - 7, "ink"), (b["halves"][1], mid + 8, z, "accent")):
                        rect(l, low - max(1, round(deep * v_ / most)), r - l, max(1, round(deep * v_ / most)), TONES[tone])
                    rect(mid - 3, top, 7, low - top, STYLE["ink"])
                    down = top
                    for t in label:
                        if mid - 40 - t.width < MARGIN:
                            raise ValueError("shorten the text (the line's label)")
                        down = write(t, mid - 40 - t.width, down) + 30
                else:
                    rect(a, low - max(1, round(deep * v / most)), z - a, max(1, round(deep * v / most)), TONES["accent" if late else "ink"])
                if year in b["marks"]:
                    said = _Text(b["marks"][year], face("sans", 66, "bold"), SPAN, "mark", figures=True)
                    write(said, min(mid - said.width // 2, MARGIN + SPAN - said.width), low - round(deep * v / most) - 26 - said.height, "emphasis" if late else "ink")
                if year in b["ticks"]:
                    said = _Text(year, face("sans", 66, "bold" if year == b["year"] else "regular"), SPAN, "year", figures=True)
                    write(said, min(max(MARGIN, mid - said.width // 2), MARGIN + SPAN - said.width), low + 22, "ink" if year == b["year"] else "body")
            rect(MARGIN, low, SPAN, 4, STYLE["muted"])
            y = low + 22 + _Text("2", face("sans", 66), SPAN, "year").height
        elif kind == "months":
            months, most, slot, deep = b["months"], max(b["months"].values()), SPAN / len(b["months"]), b["height"]
            top, low, names = y, y + 110 + deep, list(months)
            edge = lambda i: MARGIN + round(i * slot)
            for i, (month, v) in enumerate(months.items()):
                rect(edge(i) + 9, low - max(1, round(deep * v / most)), edge(i + 1) - edge(i) - 18, max(1, round(deep * v / most)), TONES["accent"])
                for said, line, color in ((b["marks"].get(month), low - round(deep * v / most) - 26, "emphasis"), (b["ticks"].get(month), None, "body")):
                    if said:
                        said = _Text(said, face("sans", 66, "bold" if line else "regular"), SPAN, "month", figures=True)
                        write(said, min(max(MARGIN, (edge(i) + edge(i + 1)) // 2 - said.width // 2), MARGIN + SPAN - said.width), line - said.height if line else low + 22, color)
            rooms = []
            for e in b["events"]:                                                  # the text stands beside its line, where the columns are low
                x = MARGIN + round(e["at"] * slot)
                rect(x - 3, top, 7, low - top, STYLE["ink"])
                clear = next((i for i, v in enumerate(months.values()) if i > e["at"] and deep * v / most > deep / 3), len(names))
                room = x - 40 - MARGIN if e["side"] == "left" else edge(clear) - x - 60
                rooms.append((e, x, room))
            wide = lambda px: all(face("sans", px, "bold" if n == 0 else "regular").getlength(s) <= room - 8 for e, x, room in rooms for n, s in enumerate(e["lines"]))
            size = next((px for px in range(84, 63, -1) if wide(px)), None)        # both events in one size
            if size is None:
                raise ValueError("shorten the text (an event is too wide)")
            for e, x, room in rooms:
                said = [_Text(s, face("sans", size, "bold" if n == 0 else "regular"), room, "event") for n, s in enumerate(e["lines"])]
                for n, s in enumerate(said):                                       # one step from line to line, whatever letters a line has
                    down = write(s, x - 40 - s.width if e["side"] == "left" else x + 40, top + said[0].first_baseline + round(1.26 * size) * n - s.first_baseline)
                if down > low - deep / 3 - 60:
                    raise ValueError("shorten the text (an event runs into the columns)")
            rect(MARGIN, low, SPAN, 4, STYLE["muted"])
            y = low + 22 + _Text("2", face("sans", 66), SPAN, "month").height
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

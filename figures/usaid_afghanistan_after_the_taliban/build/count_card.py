"""What the card says, added up from tables/afghanistan_rows.tsv, the government's own rows for Afghanistan, and held against tables/by_year.tsv and tables/summary.tsv.
"Committed" is what the file calls obligations. A partner is redacted when the file prints a label with the word "Redacted" in place of the name."""
from decimal import Decimal
import json
from words import billion, fixed, need, rows, rule, text

TABLES = ("afghanistan_rows", "by_year", "summary", "inspector_general")
SINCE = "2022"


def sums(tables):
    lines, years, summary, general = (rows(tables[n]) for n in TABLES)
    all_, barred, relief = {}, {}, Decimal(0)
    for r in lines:
        if r["kind"] == "committed":
            v, y = Decimal(r["usd"]), r["fiscal_year"]
            all_[y] = all_.get(y, 0) + v
            barred[y] = barred.get(y, 0) + (v if "Redacted" in r["partner"] else 0)
            relief += v if y >= SINCE and r["category"] == "Humanitarian Assistance" else 0
    whole = lambda v: int(fixed(v, "1"))
    need({r["fiscal_year"]: (int(r["committed"]), int(r["committed_partner_redacted"])) for r in years} == {y: (whole(all_[y]), whole(barred[y])) for y in all_}, "the count differs from tables/by_year.tsv")
    since = sum(v for y, v in all_.items() if y >= SINCE)
    black = sum(v for y, v in barred.items() if y >= SINCE)
    given = {r["what"]: r["committed"] for r in summary}
    need((given["fiscal 2022 to 2025, all"], given["of this, the partner is redacted"], given["of this, humanitarian assistance"]) == (str(whole(since)), str(whole(black)), str(whole(relief))), "the count differs from tables/summary.tsv")
    need(Decimal(".64") < black / since < Decimal(".69") and Decimal(".73") < relief / since < Decimal(".77"), "not two thirds redacted or not three quarters relief")
    return {y: (whole(all_[y]), whole(barred[y])) for y in sorted(all_)}, whole(since), whole(black), whole(relief), general


def card(tables, pictures):
    years, since, black, relief, general = sums(tables)
    cut = json.loads(pictures["CUT.json"])
    need(any(cut["marked_words"] in g["words"] and g["date"] == "2023-04-19" for g in general) and cut["marked_words"] in cut["words"], "not the inspector general's words")
    need(all(100 * c > 50 * a for y, (a, c) in years.items() if "2008" <= y <= "2013"), "names were not redacted before Kabul fell")
    two = lambda v: f"${fixed(Decimal(v) / 10**9, '.01')} billion"
    return [text("USAID's money for Afghanistan after the Taliban took Kabul", 60, (150, 130), "bold", lines=2),
            text(billion(since), 44, (340, 280), color="emphasis", face="serif"),
            text("committed in fiscal years 2022 to 2025", 70, (100, 90), color="body"),
            dict(kind="parted", high=430, after=90, parts=[dict(usd=black, value=two(black), label="name of the partner redacted", color="ink", tone="ink"),
                                                          dict(usd=since - black, value=two(since - black), label="partner named", color="emphasis", tone="accent")]),
            dict(kind="picture", file="CUT.png", marks=cut["marks"], words=cut["marked_words"], where="The inspector general for Afghanistan, testimony to Congress, April 19, 2023", after=54),
            text("Three quarters of it is humanitarian assistance.", 24, (80, 70), color="body"),
            text("Names were redacted before Kabul fell, too.", 0, (80, 70), color="body")]


ALT = "A large sum, then one wide bar for all of it in two parts. About two thirds of the bar are black, the rest is red. Below is a cut from a testimony."


def rules(tables, pictures):
    years, since, black, relief, _ = sums(tables)
    cut = json.loads(pictures["CUT.json"])
    return f"""# The rules behind the card

- The numbers are USAID's rows for Afghanistan in the government's own file (`tables/afghanistan_rows.tsv`). "Committed" is what the file calls obligations.
- The large number is fiscal years 2022 to 2025: ${since:,}. Fiscal 2022 began on October 1, 2021, six weeks after Kabul fell. The six weeks before are in fiscal 2021 and are not in the number.
- This is money for Afghanistan, not money to the Taliban. ${relief:,} of it, {100 * relief / since:.1f}%, is filed as humanitarian assistance.
- "Name of the partner redacted" is every row in which the file prints a label with the word "Redacted" in place of a name: ${black:,} since fiscal 2022, {100 * black / since:.1f}%. The file does not show who took a name out, when, or why.
- The bar is the whole sum in two parts, true to ${black:,} and ${since - black:,}.
- "Names were redacted before Kabul fell, too": in most years from 2008 to 2021 the file has no partner's name for more than half of the money for Afghanistan (`tables/by_year.tsv`, every year since 2001).
- In fiscal 2025 more was taken back than committed, -${-years['2025'][0]:,}. It is part of the large number.
- `page/CUT.png` is a cut from the {cut['document']}, page {cut['page']}. {cut['how']} The tint marks: "{cut['marked_words']}". The hash of the file and the place of the cut are in `page/CUT.json`, the words are in `tables/inspector_general.tsv`, where the document comes from is in `sources.tsv`.

`build/count.py --check` adds up the tables against each other. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
"""

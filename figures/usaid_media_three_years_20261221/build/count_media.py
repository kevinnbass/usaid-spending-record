"""Count USAID's media money by fiscal year from the government rows that this repository already holds."""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from io import StringIO
import json

ROWS_SHA256 = "95172f87914199ab602479819db0dd9de66b2d98cf3b0c51c929c9594bb38897"
LAST, POWER = 2024, ("2022", "2023", "2024")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def table(rows):
    out = StringIO(newline="")
    w = csv.DictWriter(out, list(rows[0]), delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, quotechar=None)
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def tables(data, pin=ROWS_SHA256):
    """years.tsv and places_2022_2024.tsv from rows_15153.csv."""
    need(pin is None or sha256(data).hexdigest() == pin, "not the rows file this figure was counted from")
    rows = list(csv.DictReader(StringIO(data.decode("utf-8"), newline="")))
    need({(r["International Purpose Code"], r["Managing Agency Acronym"], r["Transaction Type Name"]) for r in rows} == {("15153", "USAID", "Obligations")},
         "a row outside the label, the agency or the kind of transaction")
    need(all(r["Implementing Partner Name"].strip() for r in rows), "a row without a partner field")
    year = lambda r: r["Fiscal Year"][:4]
    black = lambda r: r["Implementing Partner Name"].endswith("Redacted")          # the record's own word, never an empty field
    total = lambda q, field="Current Dollar Amount": sum((Decimal(r[field] or 0) for r in q), Decimal(0))
    years = []
    for y in sorted({year(r) for r in rows}):
        z = [r for r in rows if year(r) == y]
        a, b = total(z), total([r for r in z if black(r)])
        years.append(dict(fiscal_year=y, committed_usd=a, redacted_usd=b, named_usd=a - b, redacted_pct=round(100 * b / a, 1),
                          committed_constant_usd=total(z, "Constant Dollar Amount")))
    three, places = [r for r in rows if year(r) in POWER], defaultdict(list)
    for r in three:
        places[r["Country Name"]].append(r)
    by_place = [dict(place=c, committed_usd=total(z), redacted_usd=total([r for r in z if black(r)])) for c, z in sorted(places.items(), key=lambda kv: -total(kv[1]))]
    return {"tables/years.tsv": table(years), "tables/places_2022_2024.tsv": table(by_place)}, years, by_place


def millions(v):
    return f"${(Decimal(v) / 10**6).quantize(Decimal(1), ROUND_HALF_UP)} million"


def spec(years, places):
    shown = [y for y in years if int(y["fiscal_year"]) <= LAST]
    need([int(y["fiscal_year"]) for y in shown] == list(range(2001, LAST + 1)), "the 24 years")
    last = shown[-3:]
    whole, black = (sum(y[k] for y in last) for k in ("committed_usd", "redacted_usd"))
    for k in ("committed_usd", "committed_constant_usd"):
        need(min(y[k] for y in last) > max(y[k] for y in shown[:-3]), "the last three are not the three biggest years")
    [ukraine] = [p for p in places if p["place"] == "Ukraine"]
    cents = (100 * ukraine["redacted_usd"] / ukraine["committed_usd"]).quantize(Decimal(1), ROUND_HALF_UP)
    return dict(name=f"{millions(whole)} for media abroad", measure=f"USAID money committed to media work, fiscal 2001 to {LAST}",
                span_label="Samantha Power’s three full years", whole=millions(whole), whole_label="committed", black=millions(black), black_label="redacted",
                key_black="Name redacted on\nthe spending record", key_grey="Named", marked_years="2022–24",
                place=f"Ukraine in those years: {cents} cents of every dollar redacted", principle="Committed, not all paid.",
                source="ForeignAssistance.gov, build of Sept. 2, 2026.", marked=3, ticks=[2001, 2005, 2010, 2015, 2020],
                bars=[dict(year=int(y["fiscal_year"]), all=int(y["committed_usd"]), black=int(y["redacted_usd"])) for y in shown])


def alt(s):
    """The card in words, for readers who cannot see it."""
    flat = lambda v: " ".join(v.splitlines())
    rows = "\n".join(f"{b['year']}: ${b['all']:,} committed, ${b['black']:,} of it redacted" for b in s["bars"])
    return (f"{s['name']}. {s['measure']}.\n\nA bar chart with one bar for each of {len(s['bars'])} fiscal years. The black part of a bar is money whose partner's name is "
            f"redacted on the spending record, the grey part is money with a named partner. The last three bars, {s['marked_years']}, are the tallest and are "
            f"marked {s['span_label']}: {s['whole']} {s['whole_label']}, {s['black']} {s['black_label']}.\n\n{s['place']}.\n{s['principle']} {flat(s['source'])}\n\n{rows}\n").encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()

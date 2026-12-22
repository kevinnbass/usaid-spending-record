"""What the card says, counted from the partner list that this repository already holds, and held against tables/parts.tsv (made by count.py).
The home of a partner is the government's own label: a sub-category that ends in "- United States" is American, in "- Non United States" foreign."""
import csv
from hashlib import sha256
from io import StringIO
import json
from decimal import Decimal, ROUND_HALF_UP

PARTNERS_SHA256 = "a7e73e52f7c08e71731b24e22ea4ec8c14ea82be7c5d1b909c2c24f914d9a157"


def need(ok, why):
    if not ok:
        raise ValueError(why)


def partners(data, pin=PARTNERS_SHA256):
    need(pin is None or sha256(data).hexdigest() == pin, "not the partner list this figure was counted from")
    return list(csv.DictReader(StringIO(data.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE))


def place(row):
    label = row["partner_subcategory"]
    if label.endswith(" - Non United States"):
        return "foreign"
    if label.endswith(" - United States"):
        kind = label.split(" - ")[0]
        return {"Enterprises": "companies", "Government": "offices"}.get(kind, "charities")
    return "multilateral" if row["partner_category"] == "Multilateral" else "international"


def sums(rows, parts):
    out = dict.fromkeys(("companies", "charities", "offices", "multilateral", "foreign", "international"), Decimal(0))
    for r in rows:
        out[place(r)] += Decimal(r["obligations"])
    listed = {(p["part"], p["partner_subcategory"]): Decimal(p["obligations_usd"]) for p in csv.DictReader(StringIO(parts.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE)}
    us = "American partners"
    want = dict(companies=listed[us, "Enterprises - United States"], offices=listed[us, "Government - United States"], foreign=listed["Foreign partners", "ALL"],
                multilateral=listed["UN bodies, the World Bank and other multilateral bodies", "ALL"], international=listed["International charities, partnerships and networks", "ALL"])
    want["charities"] = listed[us, "ALL"] - want["companies"] - want["offices"]
    need(out == want and sum(out.values()) == listed["WHOLE", "ALL"], "the count differs from tables/parts.tsv")
    return out


def spec(rows, parts):
    s = sums(rows, parts)
    whole = sum(s.values())
    us, foreign, neither = s["companies"] + s["charities"] + s["offices"], s["foreign"], s["multilateral"] + s["international"]
    billion = lambda v: f"${(v / 10**9).quantize(Decimal('.1'), ROUND_HALF_UP)} billion"
    share = lambda v: f"{(100 * v / whole).quantize(Decimal('.1'), ROUND_HALF_UP)}%"
    part = lambda key, label, tone: dict(label=label, value=billion(s[key]), share=share(s[key]), usd=int(s[key]), tone=tone)
    need(s["companies"] > foreign, "American companies are not above every foreign partner")
    return dict(measure="USAID money committed, fiscal 2001 to 2025, by home of the partner", whole=f"All of it: {billion(whole)}", bracket=f"American:\n{billion(us)}, {share(us)}", bracket_2=f"UN, World Bank, int’l charities:\n{billion(neither)}, {share(neither)}",
                pair=[dict(label="American companies", value=billion(s["companies"]), usd=int(s["companies"]), note="companies alone"),
                      dict(label="Every foreign partner", value=billion(foreign), usd=int(foreign), note="governments, charities, companies, universities")],
                parts=[part("companies", "American companies", "first"), part("charities", "American charities, universities, churches", "first 2"),
                       part("offices", "The U.S. government’s own offices", "first 3"), part("multilateral", "UN, World Bank, other multilateral bodies", "neither"),
                       part("international", "International charities and networks", "neither 2"), part("foreign", "Every foreign partner", "second")],
                principle="American means organizations in the United States, by the government’s own label.",
                limits="Committed, not all paid. The home of a partner is not where the money was spent.", source="ForeignAssistance.gov, build of Sept. 2, 2026.")


def alt(s):
    """The card in words, for readers who cannot see it."""
    a, b = s["pair"]
    rows = "\n".join(f"{p['label']}: {p['value']}, {p['share']}" for p in s["parts"])
    return (f"American companies {a['value']}, every foreign partner {b['value']}. {s['measure']}.\n\nTwo sums side by side, each over a bar on one scale. Left, {a['label']}: {a['value']}. "
            f"Right, {b['label']} ({b['note']}): {b['value']}. Below, one bar of the whole, {s['whole']}, in its parts. One bracket marks the American parts, {' '.join(s['bracket'].split())}. A second marks what is neither American nor foreign, {' '.join(s['bracket_2'].split())}.\n\n{rows}\n\n"
            f"{s['principle']} {s['limits']} {s['source']}\n").encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()

"""What the card says, counted from tables/sectors.tsv, tables/water_countries.tsv, tables/water_purposes.tsv, tables/water_words.tsv and tables/ukraine_macroeconomic.tsv, and held against tables/ranking.tsv and tables/summary.tsv, which count.py makes.
The labels are the government's own U.S. sectors. Nothing is moved from one label to another."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from io import StringIO
import json

WATER = "Water Supply and Sanitation"
POLICY = "Water sector policy and administrative management"
SUPPORT = "Macroeconomic Support"
SHORT = {"Pandemic Influenza and Other Emerging Threats (PIOET)": "Pandemic Influenza and Other Emerging Threats"}       # the abbreviation is left out
PLAIN = {"Protection, Assistance and Solutions": "humanitarian relief"}                                                   # said on the bar, the label stays as printed
TABLES = ("sectors", "water_countries", "water_purposes", "ukraine_macroeconomic", "water_words", "ranking", "summary")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def rows(data):
    return list(csv.DictReader(StringIO(data.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE))


def usd(row):
    return int(row["obligations_usd"])


def sums(tables):
    t = {n: rows(tables[n]) for n in TABLES}
    order = sorted(((usd(r), r["us_sector_name"]) for r in t["sectors"]), key=lambda x: (-x[0], x[1]))
    whole = sum(v for v, _ in order)
    need(len({n for _, n in order}) == len(order) == 40, "not 40 labels, each once")
    place = [n for _, n in order].index(WATER) + 1
    water = order[place - 1][0]
    need([(int(r["place"]), usd(r), r["us_sector_name"]) for r in t["ranking"]] == [(i, v, n) for i, (v, n) in enumerate(order, 1)], "the count differs from tables/ranking.tsv")
    for name in ("water_countries", "water_purposes"):
        need(sum(map(usd, t[name])) == water, name + " does not add up to the label")
    two = sum(usd(r) for r in t["water_countries"] if r["country_name"] in ("Jordan", "West Bank and Gaza"))
    policy = sum(usd(r) for r in t["water_purposes"] if r["international_purpose_name"] == POLICY)
    [support] = [usd(r) for r in t["ukraine_macroeconomic"] if (r["activity_name"], r["fiscal_year"]) == (SUPPORT, "2023")]
    listed = {r["what"]: (int(r["usd"]), int(r["of_usd"])) for r in t["summary"]}
    want = {"water and sanitation, U.S. government sector, committed": (water, whole), "of the water money, Jordan with the West Bank and Gaza": (two, water),
            "of the water money, purpose " + POLICY: (policy, water), "Ukraine, activity Macroeconomic Support, fiscal year 2023, against 25 years of water": (support, water)}
    need(all(listed.get(k) == v for k, v in want.items()), "the count differs from tables/summary.tsv")
    named = water + sum(int(r["activity_name_has_a_water_word_usd"]) for r in t["water_words"] if r["us_sector_name"] != WATER)       # the label, and every activity elsewhere whose name has a water word
    need({r["us_sector_name"] for r in t["water_words"]} <= {n for _, n in order}, "water_words has another label")
    return order, whole, place, water, two, policy, support, named


def spec(tables):
    order, whole, place, water, two, policy, support, named = sums(tables)
    fixed = lambda v, step: Decimal(v).quantize(Decimal(step), ROUND_HALF_UP)
    billion = lambda v: f"${fixed(Decimal(v) / 10**9, '.1')} billion"
    pct = lambda v, of, step: f"{fixed(Decimal(100 * v) / of, step)}%"
    cents = lambda v, step: fixed(Decimal(100 * v) / whole, step)
    need((cents(water, "1"), cents(whole - water, "1")) == (1, 99), "not one cent and 99")
    top = order[:place]
    need(support > 2 * water, "the one activity is not above twice the water money")
    [macro] = [i for i, (_, n) in enumerate(order, 1) if n == "Macroeconomic Foundation for Growth"]
    return dict(measure="Every USAID dollar by its label, fiscal 2001 to 2025",
                pair=[dict(label="“Water Supply\nand Sanitation”", value="1 cent", usd=water, note=f"{billion(water)}, {pct(water, whole, '.01')}"),
                      dict(label="Everything\nelse", value="99 cents", usd=whole - water, note=f"{billion(whole - water)}, {pct(whole - water, whole, '.01')}")],
                heading=f"The {place} largest of {len(order)} labels, in cents of a dollar", rest=f"The other {len(order) - place}: {cents(sum(v for v, _ in order[place:]), '.1')}",
                rows=[dict(place=str(i), label=SHORT.get(n, n), value=str(cents(v, ".1")), usd=v, plain=PLAIN.get(n, ""), mark=n == WATER) for i, (v, n) in enumerate(top, 1)],
                apart=dict(label=f"“{SUPPORT}” for Ukraine", value=billion(support), usd=support, note=f"One activity in fiscal 2023 alone, inside label {macro}."),
                inside=f"Of the water money, {pct(two, water, '1')} is for Jordan and the West Bank and Gaza, and {pct(policy, water, '1')} is filed under “{POLICY}”.",
                principle=f"This counts one label. Water in refugee camps is filed under humanitarian relief. Counting every activity named after water, about {cents(named, '1')} cents.",
                source="Committed, not all paid. ForeignAssistance.gov, build of Sept. 2, 2026.")


def alt(s):
    """The card in words, for readers who cannot see it."""
    flat = lambda t: " ".join(t.split())
    a, b = s["pair"]
    listed = "\n".join(f"{r['place']}. {r['label']}{' (' + r['plain'] + ')' if r['plain'] else ''}: {r['value']}" for r in s["rows"])
    return (f"{flat(a['label'])}: {a['value']} of every USAID dollar. {flat(b['label'])}: {b['value']}. {s['measure']}.\n\nTwo numbers side by side over one bar of a whole dollar, with a thin slice of it marked. "
            f"Left, {flat(a['label'])}: {a['value']}, {a['note']}. Right, {flat(b['label'])}: {b['value']}, {b['note']}. Below, ranked bars. {s['heading']}. Water is the last of them and marked.\n\n{listed}\n{s['rest']}\n\n"
            f"Set apart: {s['apart']['label']}: {s['apart']['value']}. {s['apart']['note']}\n\n{s['inside']} {s['principle']} {s['source']}\n").encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()

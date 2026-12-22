"""What the card says, counted from tables/sectors.tsv, tables/years.tsv and tables/admin_activities.tsv, and held against the three tables that count.py makes.
The labels are the government's own U.S. sectors. Nothing is moved from one label to another."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from io import StringIO
import json

ADMIN, WATER, SCHOOL = "Direct Administrative Costs", "Water Supply and Sanitation", "Basic Education"
SELF = "U.S. Government - U.S. Agency for International Development"
REDACTED, TRAVEL = "USAID redacted this field", "USAID Travel and Transportation"
EMBASSY = "USAID share to construct new embassy compounds"                                 # the activity is named "Capital Security Cost Sharing - " and these words
TABLES = ("sectors", "years", "admin_activities", "comparison", "by_year", "inside")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def rows(data):
    return list(csv.DictReader(StringIO(data.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE))


def sums(tables):
    t = {n: rows(tables[n]) for n in TABLES}
    usd = lambda r: int(r["obligations_usd"])
    one = lambda name: sum(usd(r) for r in t["sectors"] if r["us_sector_name"] == name)
    group = lambda name: sum(usd(r) for r in t["sectors"] if r["us_category_name"] == name)
    whole = sum(usd(r) for r in t["sectors"])
    admin, water, school = one(ADMIN), one(WATER), one(SCHOOL)
    out = dict(admin=admin, school=school, water=water, health=group("Health") - water, relief=group("Humanitarian Assistance"))
    out["other"] = whole - sum(out.values())
    kept = [r for r in t["sectors"] if r["us_sector_name"] not in (ADMIN, SCHOOL) and r["us_category_name"] not in ("Health", "Humanitarian Assistance")]
    need(out["other"] == sum(map(usd, kept)), "the rest is not the sum of its labels")

    named = [r for r in t["admin_activities"]]
    need(sum(map(usd, named)) == admin, "the activities do not add up to the label")
    hidden = [r for r in named if r["activity_name"].startswith(REDACTED)]
    inside = dict(redacted=sum(map(usd, hidden)), own=sum(usd(r) for r in hidden if r["implementing_partner_name"] == SELF), travel=sum(usd(r) for r in named if r["activity_name"] == TRAVEL),
                  embassy=sum(usd(r) for r in named if r["activity_name"] == "Capital Security Cost Sharing - " + EMBASSY))

    years = {}
    for r in t["years"]:
        years.setdefault(r["fiscal_year"], {})[r["us_sector_name"]] = usd(r)
    need(sorted(years) == [str(y) for y in range(2001, 2026)], "not the 25 years 2001 to 2025")
    need(all(sum(y.get(k, 0) for y in years.values()) == v for k, v in ((ADMIN, admin), (WATER, water), (SCHOOL, school))), "the years do not add up to the labels")
    ahead = sum(y[ADMIN] > y[WATER] + y[SCHOOL] for y in years.values())

    [line] = [r for r in t["comparison"] if r["label_system"] == "U.S. government sector" and r["money"] == "committed"]
    need([int(line[k]) for k in ("administrative_usd", "water_and_sanitation_usd", "basic_education_usd", "together_usd")] == [admin, water, school, water + school], "the count differs from tables/comparison.tsv")
    listed = {r["what"]: usd(r) for r in t["inside"]}
    need((listed["the name of the activity is redacted"], listed["of it, USAID itself is the listed partner"], listed[TRAVEL], listed["Capital Security Cost Sharing - " + EMBASSY], listed["all"]) == (*inside.values(), admin), "the count differs from tables/inside.tsv")
    table = [r for r in t["by_year"] if r["label_system"] == "U.S. government sector"]
    need({r["fiscal_year"]: (int(r["administrative_usd"]), int(r["water_and_sanitation_usd"]) + int(r["basic_education_usd"])) for r in table} == {k: (y[ADMIN], y[WATER] + y[SCHOOL]) for k, y in years.items()}, "the count differs from tables/by_year.tsv")
    return out, inside, ahead, len(years)


def spec(tables):
    s, inside, ahead, years = sums(tables)
    whole, both = sum(s.values()), s["water"] + s["school"]
    tenth = lambda v: Decimal(v).quantize(Decimal(".1"), ROUND_HALF_UP)
    billion = lambda v: f"${tenth(Decimal(v) / 10**9)} billion"
    million = lambda v: f"${(Decimal(v) / 10**6).quantize(Decimal(1), ROUND_HALF_UP)} million"
    share = lambda v: f"{tenth(Decimal(100 * v) / whole)}%"
    part = lambda key, label, tone: dict(label=label, value=billion(s[key]), share=share(s[key]), usd=s[key], tone=tone)
    need(ahead == years == 25, "the first sum is not ahead in every year")
    return dict(measure="USAID money committed, fiscal 2001 to 2025", whole=f"All of it: {billion(whole)}", first_share=share(s["admin"]), second_share=share(both),
                pair=[dict(label="“Direct\nAdministrative Costs”", value=billion(s["admin"]), usd=s["admin"], note=f"{tenth(Decimal(s['admin']) / both)} times as much,\nahead in all {ahead} years"),
                      dict(label="Water, sanitation\nand basic education", value=billion(both), usd=both, note="put together")],
                parts=[part("admin", "“Direct Administrative Costs”", "first"), part("school", "Basic education", "second"), part("water", "Water supply and sanitation", "second 2"),
                       part("health", "Health, without water", "rest"), part("relief", "Humanitarian aid", "rest 2"), part("other", "Everything else", "rest 3")],
                inside=[dict(label="Activity name redacted", value=billion(inside["redacted"]), usd=inside["redacted"], note=f"USAID itself is the listed partner on {billion(inside['own'])} of it."),
                        dict(label=f"“{TRAVEL}”", value=million(inside["travel"]), usd=inside["travel"], note=""),
                        dict(label="USAID share, “new embassy compounds”", value=million(inside["embassy"]), usd=inside["embassy"], note="")],
                principle="The label is the government’s own.",
                limits="The nearest published definition, “Administration and Oversight” (State Department), names salaries, housing, travel, rent, IT and vehicle fuel.",
                source="Committed, not all paid. ForeignAssistance.gov, build of Sept. 2, 2026.")


def alt(s):
    """The card in words, for readers who cannot see it."""
    flat = lambda t: " ".join(t.split())
    a, b = s["pair"]
    lines = []
    for p in s["parts"]:
        lines.append(f"{p['label']}: {p['value']}, {p['share']}")
        if p["tone"] == "first":
            lines += [f"  inside it, {i['label']}: {i['value']}." + (f" {i['note']}" if i["note"] else "") for i in s["inside"]]
    listed = "\n".join(lines)
    return (f"{flat(a['label'])} {a['value']}, {flat(b['label'])[0].lower() + flat(b['label'])[1:]} {b['note']} {b['value']}. {s['measure']}.\n\nTwo sums side by side, each over a bar on one scale. Left, {flat(a['label'])}: {a['value']}, {flat(a['note'])}. "
            f"Right, {flat(b['label'])}, {b['note']}: {b['value']}. Below, one bar of the whole, {s['whole']}, in its parts. The left sum is {s['first_share']} of it, the right sum {s['second_share']}.\n\n{listed}\n\n"
            f"{s['principle']} {flat(s['limits'])} {s['source']}\n").encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()

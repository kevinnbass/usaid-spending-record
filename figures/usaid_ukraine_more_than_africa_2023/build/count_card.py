"""What the card says, counted from tables/countries_by_year.tsv and tables/ukraine_2023.tsv, and held against the tables that count.py makes.
Africa is the file's region "Sub-Saharan Africa" with Algeria, Egypt, Libya, Morocco and Tunisia."""
from words import billion, need, rows, rule, text

TABLES = ("countries_by_year", "ukraine_2023", "comparison", "by_year", "summary")
NORTH = ("Algeria", "Egypt", "Libya", "Morocco", "Tunisia")
SUPPORT = "Macroeconomic Support"


def sums(tables):
    t = {n: rows(tables[n]) for n in TABLES}
    out = {}
    for money in ("obligations_usd", "disbursements_usd"):
        years = {}
        for r in t["countries_by_year"]:
            y = years.setdefault(r["fiscal_year"], dict(ukraine=0, africa=0, world=0))
            key = "ukraine" if r["country_name"] == "Ukraine" else "world" if r["country_name"] == "World" else "africa" if r["region_name"] == "Sub-Saharan Africa" or r["country_name"] in NORTH else None
            if key:
                y[key] += int(r[money])
        need(sorted(years) == [str(y) for y in range(2001, 2026)], "not the 25 years 2001 to 2025")
        out[money] = years
    for r, money in zip(t["comparison"], out):
        y = out[money]["2023"]
        need([int(r[k]) for k in ("ukraine_usd", "africa_usd", "filed_under_world_usd", "africa_with_all_of_world_usd")] == [y["ukraine"], y["africa"], y["world"], y["africa"] + y["world"]], "the count differs from tables/comparison.tsv")
    for r in t["by_year"]:
        need((int(r["ukraine_committed_usd"]), int(r["africa_committed_usd"])) == tuple(out["obligations_usd"][r["fiscal_year"]][k] for k in ("ukraine", "africa")), "the count differs from tables/by_year.tsv")
    ahead = {m: [y for y, v in sorted(years.items()) if v["ukraine"] > v["africa"]] for m, years in out.items()}
    one = [(int(r["obligations_usd"]), r["implementing_partner_name"]) for r in t["ukraine_2023"] if r["activity_name"] == SUPPORT]
    need(sum(int(r["obligations_usd"]) for r in t["ukraine_2023"]) == out["obligations_usd"]["2023"]["ukraine"], "the activities do not add up to Ukraine")
    need(len(one) == 1 and one[0][1] == "World Bank Group", "not one activity through the World Bank")
    return out["obligations_usd"], out["disbursements_usd"], ahead, one[0][0]


def card(tables, pictures=None):
    years, paid, ahead, one = sums(tables)
    c, p = years["2023"], paid["2023"]
    need(all(v == ["2023"] for v in ahead.values()), "2023 is not the only year")
    need(c["ukraine"] < c["africa"] + c["world"] < c["ukraine"] * 1.06, "Africa with all of World is not just ahead")
    return [text("USAID money committed in fiscal 2023", 66, (104, 88), color="body"),
            dict(kind="pair", bars=True, after=64, sides=[
                dict(label="Ukraine", value=billion(c["ukraine"]), color="emphasis", parts=[dict(usd=one, tone="accent"), dict(usd=c["ukraine"] - one, tone="accent 2")],
                     note=f"{billion(one)} of it is one activity, “{SUPPORT}”, through the World Bank."),
                dict(label="All of Africa", value=billion(c["africa"]), color="ink", parts=[dict(usd=c["africa"], tone="ink")], note="every country and region of the continent")]),
            rule(56), dict(kind="lone", label="Filed under “World”, no country named", value=billion(c["world"]), usd=c["world"], full=c["ukraine"], tone="grey", note="With every dollar of it Africa would be just ahead.", after=60),
            rule(50), text("2023 is the only year from 2001 to 2025 in which Ukraine is ahead.", 44, (84, 76), "bold"),
            dict(kind="years", years={y: [v["ukraine"], v["africa"]] for y, v in sorted(years.items())}, strong="2023", names=["Ukraine", "All of Africa"], height=520, after=60),
            text(f"Committed, not all paid. Paid out: {billion(p['ukraine'])} against {billion(p['africa'])}.", 32, (80, 74), color="body"),
            text("ForeignAssistance.gov, build of Sept. 2, 2026.", 0, (80, 74), color="body")]


ALT = "Two numbers side by side, each over a bar on one scale. Most of the Ukraine bar is marked as one activity. A third, grey bar on the same scale stands apart."


def rules(tables, pictures=None):
    years, paid, ahead, one = sums(tables)
    c, p = years["2023"], paid["2023"]
    near = min(((v["africa"] - v["ukraine"], y) for y, v in years.items() if y != "2023"))
    return f"""# The rules behind the card

- Every sum is obligations of USAID as the managing agency in fiscal year 2023, October 1, 2022 to September 30, 2023, unless the card says "paid out".
- "Ukraine" is the country name Ukraine: ${c['ukraine']:,}. The strong part of its bar is the one activity "{SUPPORT}", partner World Bank Group: ${one:,}.
- "All of Africa" is the file's region "Sub-Saharan Africa" with {', '.join(NORTH[:-1])} and {NORTH[-1]}: ${c['africa']:,}.
- "World" is the money filed under that name and under no country: ${c['world']:,}. Africa with all of it has ${c['africa'] + c['world']:,}, {100 * (c['africa'] + c['world'] - c['ukraine']) / c['ukraine']:.1f}% more than Ukraine.
- Paid out in the same year: ${p['ukraine']:,} for Ukraine and ${p['africa']:,} for Africa.
- The small bars are the same two sums for each fiscal year from 2001 to 2025 (`tables/by_year.tsv`), on one scale. Ukraine is ahead in 2023 alone, committed and paid out. The closest other year is {near[1]}, Africa ahead by ${near[0]:,}.
- Each sum is rounded by itself, from the exact sum.

`build/count.py --check` recounts the tables. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
"""

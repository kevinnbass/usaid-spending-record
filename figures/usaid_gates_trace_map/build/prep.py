#!/usr/bin/env python3
"""prep.py: read the checked tables in record/inputs/ and write record/record.tsv and record/nodes.json under the output folder
(default rebuilt/; a folder given as the one argument instead).
Every number drawn or printed on the trace map comes from here; build.py reads only these two files.
Writes a new file and renames it into place; removes nothing."""
import csv, json, os, sys
from decimal import Decimal as D

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the entry folder
OUTROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ENTRY, "rebuilt")
# the checked tables (AUDIT.md): every figure is drawn from these, which carry correction 1 (UNAIDS)
OC = "record/inputs/ORG_CATEGORY_checked.tsv"
TOT = "record/inputs/TOTALS_checked.tsv"
ACT = "record/inputs/ACTIVITIES_TOP_checked.tsv"
OUT = os.path.join(OUTROOT, "record")
THRESH = D("1500000000")  # the written rule: USAID prime obligations FY2001-FY2025 of $1.5 billion or more

CATS = [  # (key in ORG_CATEGORY, the government's name)
    ("health", "Health"),
    ("humanitarian_assistance", "Humanitarian Assistance"),
    ("economic_development", "Economic Development"),
    ("peace_and_security", "Peace and Security"),
    ("democracy_human_rights_and_governance", "Democracy, Human Rights, and Governance"),
    ("education_and_social_services", "Education and Social Services"),
    ("environment", "Environment"),
    ("program_support", "Program Support"),
    ("multi_sector", "Multi-sector"),
]
MFG = "fa_economic_development_of_which_macroeconomic_foundation_for_growth"


def rows(p):
    return list(csv.DictReader(open(os.path.join(ENTRY, p), encoding="utf-8"), delimiter="\t"))


def d(x):
    return D(x) if x not in ("", None) else D(0)


oc = rows(OC)
byid = {r["row_id"]: r for r in oc}
tot = rows(TOT)
act = rows(ACT)

# The input tables already carry correction 1 (UNAIDS: the lines printed with an "M" after the award number; AUDIT.md).

REC = []  # id, value, kind, source_file, source_row, source_column, note


def rec(i, v, kind, src, row, col, note=""):
    if (src == TOT and "shared_848" in row) or (src == OC and "OTHERS" in str(row)) or (src == OC and row == "R0027"):
        note = (note + "; " if note else "") + "checked table: the category reader's F1 (UNAIDS's M lines) applied"
    REC.append([i, str(v), kind, src, row, col, note])
    return v


# ---------- the whole
in_tot = [r for r in oc if r["in_totals"] == "yes"]
orgs_in = [r for r in in_tot if r["row_kind"] == "organisation"]
chans = [r for r in in_tot if r["row_kind"] == "World Bank channel"]
ibrd = byid["R0001"]
ifc = byid["R0021"]
assert ifc["row_kind"].startswith("organisation (HELD)")
n_all = len(orgs_in) + 1 + 1  # + the World Bank (as channels) + the IFC (held)
n_drawn = len(orgs_in) + 1
usaid_total = sum(d(r["usas_prime_span"]) for r in in_tot)
gates_total_drawn = sum(d(r["gates_committed_reader"]) for r in orgs_in) + d(ibrd["gates_committed_reader"])
gates_total_848 = gates_total_drawn + d(ifc["gates_committed_reader"])
rec("W.n_organisations", n_all, "count", OC, "organisation rows + R0001 + R0021", "row_kind", "848 on proof (reader)")
rec("W.n_drawn", n_drawn, "count", OC, "in_totals=yes organisations + R0001", "row_kind", "IFC held out")
rec("W.usaid_total", usaid_total, "usd", OC, "in_totals=yes", "usas_prime_span", "sum")
rec("W.gates_total_drawn", gates_total_drawn, "usd", OC, "in_totals=yes organisations + R0001", "gates_committed_reader", "sum")
rec("W.gates_total_848", gates_total_848, "usd", OC, "the above + R0021", "gates_committed_reader", "owner: $54,224,931,931")
rec("W.ifc_usaid", d(ifc["usas_prime_span"]), "usd", OC, "R0021", "usas_prime_span", "held")
rec("W.ifc_gates", d(ifc["gates_committed_reader"]), "usd", OC, "R0021", "gates_committed_reader", "held")
assert gates_total_848 == D("54224931931"), gates_total_848

# ---------- the nodes, by the written rule
named = [r for r in orgs_in if d(r["usas_prime_span"]) >= THRESH]
named.sort(key=lambda r: -d(r["usas_prime_span"]))
cmap = {c["row_id"]: c for c in chans}
top_act = {}
for a in act:
    if a["kind"] == "top5" and a["activity_rank"] == "1":
        top_act[a["reader_org"]] = a
ch_act = {}
for a in act:
    if a["kind"] == "top5" and a["reader_org"] == "R0001" and a["world_bank_channel"]:
        ch = a["world_bank_channel"]
        if ch not in ch_act or d(a["fa_obligations_span_attributed"]) > d(ch_act[ch]["fa_obligations_span_attributed"]):
            ch_act[ch] = a

CHAN_LABEL = {
    "R0001-C1": "three awards for Ukraine",
    "R0001-C2": "the Global Fund contribution it held as trustee",
    "R0001-C3": "the CGIAR fund",
    "R0001-C4": "the Global Partnership for Education fund",
    "R0001-C5": "other awards",
}


def pipe_parts(r):
    """USAspending width split: reached part by ForeignAssistance.gov category shares; the rest not reached."""
    span = d(r["usas_prime_span"])
    found = d(r["usas_span_awards_found_in_fa"])
    fa = d(r["fa_reached_obligations_span"])
    parts = []
    for k, name in CATS:
        v = d(r[f"fa_{k}"])
        if k == "economic_development":
            m = d(r[MFG])
            parts.append(["Economic Development: Macroeconomic Foundation for Growth", m])
            parts.append(["Economic Development", v - m])
        else:
            parts.append([name, v])
    return span, found, fa, parts


NODES = []


def node_from(r, nid, label, list_name, kind, gates, activity=None, act_src=None, extra=None, tag=False, pipes=None):
    n = dict(id=nid, label=label, list_name=list_name, kind=kind, gates=str(gates), activity=activity, extra=extra or [],
             tag=tag, pipes=[])
    for (pr, plabel) in (pipes or [(r, "")]):
        span, found, fa, parts = pipe_parts(pr)
        n["pipes"].append(dict(row=pr["row_id"], label=plabel, span=str(span), found=str(found), fa=str(fa),
                               parts=[[a, str(b)] for a, b in parts]))
        rec(f"{nid}.usaid{('.' + pr['row_id']) if pipes else ''}", span, "usd", OC, pr["row_id"], "usas_prime_span")
        rec(f"{nid}.found{('.' + pr['row_id']) if pipes else ''}", found, "usd", OC, pr["row_id"], "usas_span_awards_found_in_fa")
        rec(f"{nid}.fa{('.' + pr['row_id']) if pipes else ''}", fa, "usd", OC, pr["row_id"], "fa_reached_obligations_span")
        for a, b in parts:
            rec(f"{nid}.cat.{a}{('.' + pr['row_id']) if pipes else ''}", b, "usd (FA, drawn as share)", OC, pr["row_id"],
                "fa_<category> (Macroeconomic part: " + MFG + ")")
    n["usaid"] = str(sum(D(p["span"]) for p in n["pipes"]))
    n["reached_pct"] = str((sum(min(D(p["found"]), D(p["span"])) for p in n["pipes"]) / D(n["usaid"]) * 100).quantize(D("0.1")))
    rec(f"{nid}.reached_pct", n["reached_pct"], "pct", OC, ";".join(p["row"] for p in n["pipes"]), "usas_span_awards_found_in_fa / usas_prime_span",
        "computed; equals reached_share_of_usas_span_pct where one row")
    if len(n["pipes"]) == 1 and n["pipes"][0]["row"] in byid:
        assert n["reached_pct"] == byid[n["pipes"][0]["row"]]["reached_share_of_usas_span_pct"], (nid, n["reached_pct"])
    rec(f"{nid}.gates", gates, "usd", OC, r["row_id"] if r is not None else "", "gates_committed_reader")
    if activity:
        rec(f"{nid}.activity", activity, "activity name as printed", ACT, act_src, "fa_activity_name_as_printed")
    NODES.append(n)
    return n


# World Bank group (the IBRD only as its channels; C2 drawn into the Global Fund node)
wb_nodes = []
for cid in ("R0001-C1", "R0001-C3", "R0001-C4", "R0001-C5"):
    c = cmap[cid]
    a = ch_act.get(cid)
    n = node_from(c, "N_" + cid, "World Bank (IBRD): " + CHAN_LABEL[cid], ibrd["name_on_gates_list"], "wb_channel", 0,
                  activity=a["fa_activity_name_as_printed"] if a else None,
                  act_src=f"reader_org R0001, fa_activity_id {a['fa_activity_id']}" if a else None)
    n["gates"] = None
    wb_nodes.append(n)
rec("WB.gates", d(ibrd["gates_committed_reader"]), "usd", OC, "R0001", "gates_committed_reader", "the Bank's whole, never split by channel")
rec("WB.usaid_all_channels", sum(d(cmap[c]["usas_prime_span"]) for c in cmap), "usd", OC, "R0001-C1..C5", "usas_prime_span", "sum")

for r in named:
    rid = r["row_id"]
    a = top_act.get(rid)
    label = r["name_on_gates_list"]
    if rid == "R0012":
        label = "Mercy Corps (Prosper Global since September 2026)"
    if rid == "R0022":
        label = "Global Communities, Inc. | Global Communities"
    extra = []
    pipes = None
    if rid == "R0003":
        pipes = [(r, "its own award"), (cmap["R0001-C2"], "through the World Bank as trustee (the IBRD's part)")]
        extra.append("its own award and the World Bank's trustee award")
    if rid == "R0007":
        extra.append('Gates: $0.32 billion to "UNICEF Headquarters" (two grants of 2008) and $2.14 billion to the United States Fund for UNICEF, a separate body')
    tag = rid == "R0005"
    if tag:
        assert "72061121LA00002" in r["catalogue_awards_named_in_usaid_files"]
        ta = [x for x in act if x["reader_org"] == "R0005" and x["usaspending_fain"] == "72061121LA00002"]
        assert len(ta) == 1, ta
        rec("N_R0005.tag_award_usd", ta[0]["fa_obligations_span_attributed"], "usd", ACT,
            "reader_org=R0005 usaspending_fain=72061121LA00002 (kind: award named in the USAID Files)", "fa_obligations_span_attributed",
            "the tagged award's amount; the USAID owner (2026-12-08, item 4) reads $11,385,020 obligated on the whole award in the saved USAspending record; never summed")
    node_from(r, "N_" + rid, label, r["name_on_gates_list"], "org", d(r["gates_committed_reader"]),
              activity=a["fa_activity_name_as_printed"] if a else None,
              act_src=f"reader_org {rid}, activity_rank 1, fa_activity_id {a['fa_activity_id']}" if a else None,
              extra=extra, tag=tag, pipes=pipes)

# the other organisations, as one node
named_ids = {r["row_id"] for r in named}
others = [r for r in orgs_in if r["row_id"] not in named_ids]
agg = {k: D(0) for k in ["usas_prime_span", "usas_span_awards_found_in_fa", "fa_reached_obligations_span", MFG] + [f"fa_{k}" for k, _ in CATS]}
for r in others:
    for k in agg:
        agg[k] += d(r[k])
agg_row = {k: str(v) for k, v in agg.items()}
agg_row["row_id"] = "OTHERS"
og = sum(d(r["gates_committed_reader"]) for r in others)
n = node_from(agg_row, "N_OTHERS", f"the other {len(others)} organisations on both lists", "", "others", og)
rec("OTHERS.n", len(others), "count", OC, "in_totals=yes organisations below $1.5 billion", "row_kind")

# order: World Bank group first (its USAID total is the largest), then by USAID obligations, others last
ORDER = [x["id"] for x in wb_nodes] + ["N_" + r["row_id"] for r in named] + ["N_OTHERS"]
# checks of the whole
drawn_usaid = sum(D(x["usaid"]) for x in NODES)
assert drawn_usaid == usaid_total, (drawn_usaid, usaid_total)
drawn_gates = sum(D(x["gates"]) for x in NODES if x["gates"] is not None) + d(ibrd["gates_committed_reader"])
assert drawn_gates == gates_total_drawn

# ---------- the story's numbers
def u(rid):
    return d(byid[rid]["usas_prime_span"])
five = u("R0002") + u("R0001-C1") + u("R0003") + u("R0001-C2") + u("R0004") + u("R0007")
rec("S.five_lines", five, "usd", OC, "R0002+R0001-C1+R0003+R0001-C2+R0004+R0007", "usas_prime_span", "sum")
rec("S.five_share_pct", (five / usaid_total * 100).quantize(D("0.1")), "pct", OC, "S.five_lines / W.usaid_total", "", "computed")
named_g = [(x["label"], D(x["gates"]), D(x["usaid"])) for x in NODES if x["kind"] == "org"]
by_g = sorted(named_g, key=lambda t: -t[1])[:3]
for i, (lab, g, us) in enumerate(by_g, 1):
    rec(f"S.largest_gates_{i}", f"{lab}|{g}", "label|usd", OC, lab, "gates_committed_reader", "largest commitments among the named")
near = sorted(named_g, key=lambda t: -(min(t[1], t[2]) / max(t[1], t[2]) if max(t[1], t[2]) > 0 else 0))[:3]
for i, (lab, g, us) in enumerate(near, 1):
    rec(f"S.nearest_{i}", f"{lab}|{(min(g, us) / max(g, us)).quantize(D('0.001'))}", "label|ratio", OC, lab,
        "gates_committed_reader / usas_prime_span", "smaller over larger")
rec("S.others_gates_share_pct", (og / gates_total_drawn * 100).quantize(D("0.1")), "pct", OC, "OTHERS gates / W.gates_total_drawn", "", "computed")
rec("S.others_usaid_share_pct", (D(n["usaid"]) / usaid_total * 100).quantize(D("0.1")), "pct", OC, "OTHERS usaid / W.usaid_total", "", "computed")

# ---------- the strip (TOTALS.tsv)
STRIP = {}
for g in ("shared_848", "all_usaid_managed"):
    STRIP[g] = []
    for t in tot:
        if t["group"] == g:
            STRIP[g].append([t["line"], t["obligations"], t["share_of_line_total_pct"]])
            rec(f"T.{g}.{t['line']}", t["share_of_line_total_pct"], "pct", TOT, f"group={g} line={t['line']}", "share_of_line_total_pct")
            rec(f"T.{g}.{t['line']}.usd", t["obligations"], "usd", TOT, f"group={g} line={t['line']}", "obligations")
sh = [t for t in tot if t["group"] == "shared_848"][0]
rec("T.reached_pct", sh["reached_share_of_usas_span_pct"], "pct", TOT, "group=shared_848", "reached_share_of_usas_span_pct")
rec("T.withheld_pct", sh["fa_reached_partner_name_withheld_pct"], "pct", TOT, "group=shared_848", "fa_reached_partner_name_withheld_pct")
rec("T.usas_found", sh["usas_span_awards_found_in_fa"], "usd", TOT, "group=shared_848", "usas_span_awards_found_in_fa")
assert D(sh["usas_prime_span"]) == usaid_total
hum_health_mfg = sum(D(t["share_of_line_total_pct"]) for t in tot if t["group"] == "shared_848" and t["line"] in (
    "Health", "Humanitarian Assistance", "Macroeconomic Foundation for Growth (budget support to governments)"))
rec("S.health_hum_mfg_pct", hum_health_mfg, "pct", TOT, "shared_848 Health + Humanitarian Assistance + Macroeconomic", "share_of_line_total_pct", "sum of printed shares")
hh = sum(D(t["share_of_line_total_pct"]) for t in tot if t["group"] == "shared_848" and t["line"] in ("Health", "Humanitarian Assistance"))
rec("S.health_hum_pct", hh, "pct", TOT, "shared_848 Health + Humanitarian Assistance", "share_of_line_total_pct", "sum of printed shares")

os.makedirs(OUT, exist_ok=True)
tmp = f"{OUT}/record.tsv.new"
with open(tmp, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["id", "value", "kind", "source_file", "source_row", "source_column", "note"])
    w.writerows(REC)
os.replace(tmp, f"{OUT}/record.tsv")
tmp = f"{OUT}/nodes.json.new"
json.dump(dict(order=ORDER, nodes=NODES, strip=STRIP, threshold=str(THRESH), n_others=len(others)), open(tmp, "w"), indent=1)
os.replace(tmp, f"{OUT}/nodes.json")
print("records", len(REC), "nodes", len(NODES))
for i in ("W.n_organisations", "W.n_drawn", "W.usaid_total", "W.gates_total_drawn", "W.gates_total_848", "S.five_lines", "S.five_share_pct",
          "S.health_hum_mfg_pct", "S.health_hum_pct", "OTHERS.n", "S.others_gates_share_pct", "S.others_usaid_share_pct", "WB.gates",
          "WB.usaid_all_channels", "T.reached_pct", "T.withheld_pct"):
    print(i, [r[1] for r in REC if r[0] == i][0])
for r in REC:
    if r[0].startswith("S.largest") or r[0].startswith("S.nearest"):
        print(r[0], r[1])
for x in NODES:
    print(x["id"], x["label"][:48], round(float(x["usaid"]) / 1e9, 2), x["gates"] and round(float(x["gates"]) / 1e9, 2), (x["activity"] or "")[:60])

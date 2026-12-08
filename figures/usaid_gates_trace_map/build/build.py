#!/usr/bin/env python3
"""build.py: draw the trace map from record/record.tsv and record/nodes.json under the output folder (written by prep.py).
Run: python -I -B build/build.py [output folder, default rebuilt/] (Playwright with Google Chrome; REPRODUCE.md)
Writes, in the output folder, figure.html, figure.png, figure_1600.png, figure_1200.png, figure_560.png, elements.tsv, layout.json.
Writes new files and renames them into place; removes nothing."""
import csv, html, json, os, sys
from decimal import Decimal as D
from playwright.sync_api import sync_playwright
from PIL import Image

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the entry folder
OUTROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ENTRY, "rebuilt")
OUT = OUTROOT
REC = {r["id"]: r for r in csv.DictReader(open(f"{OUT}/record/record.tsv", encoding="utf-8"), delimiter="\t")}
NJ = json.load(open(f"{OUT}/record/nodes.json"))
NODES = {n["id"]: n for n in NJ["nodes"]}

W = 1600
M = 36
FONT = "Inter, 'Liberation Sans', Arial, sans-serif"
PAPER, INK, MUTED, RULE = "#F6F3EC", "#1E1E1E", "#55524C", "#CFC9BC"
GATES = "#8E8A82"
COL = {  # the government's nine US Categories (Humanitarian Assistance the one accent) and the named part of Economic Development
    "Humanitarian Assistance": "#D2452B",
    "Health": "#2E5C8A",
    "Economic Development: Macroeconomic Foundation for Growth": "#0F4F4B",
    "Economic Development": "#4E9A93",
    "Education and Social Services": "#8FB3D9",
    "Democracy, Human Rights, and Governance": "#7B5EA7",
    "Peace and Security": "#5E6B78",
    "Environment": "#7FA650",
    "Program Support": "#C2A46E",
    "Multi-sector": "#A9A6A0",
}
ORDER_CATS = list(COL.keys())
TEXT_ON = {k: "#FFFFFF" for k in COL}
TEXT_ON.update({"Education and Social Services": INK, "Program Support": INK, "Environment": INK, "Multi-sector": INK})
S_PER_B = 2.2  # pixels (at 1600 wide) per billion dollars, one scale for both sides


def v(i):
    return REC[i]["value"]


def bn(x, dp=2):
    return f"${D(x) / D(10**9):,.{dp}f}"


def money(x):
    x = D(x)
    if abs(x) >= D(10**9):
        return f"${x / D(10**9):.2f}B"
    return f"${x / D(10**6):.1f}M"


# ------------------------------------------------------------------ text measuring in the browser
_page = None
_cache = {}


def tw(text, size, weight=400, italic=False):
    k = (text, size, weight, italic)
    if k not in _cache:
        _cache[k] = _page.evaluate(
            """([t, sz, wt, it, f]) => { let s = document.getElementById('m'); if (!s) { s = document.createElementNS('http://www.w3.org/2000/svg','svg');
            s.id='m'; document.body.appendChild(s);} const e = document.createElementNS('http://www.w3.org/2000/svg','text');
            e.setAttribute('font-size', sz); e.setAttribute('font-weight', wt); e.setAttribute('font-family', f); if (it) e.setAttribute('font-style','italic');
            e.textContent = t; s.appendChild(e); const w = e.getComputedTextLength(); e.remove(); return w; }""",
            [text, size, weight, italic, FONT])
    return _cache[k]


def wrap(text, size, weight, maxw, italic=False):
    out, cur = [], ""
    for w_ in text.split(" "):
        t = (cur + " " + w_).strip()
        if not cur or tw(t, size, weight, italic) <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = w_
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ elements
SV = []       # svg pieces in paint order
ELEM = []     # element id, kind, text, sources


def T(eid, x, y, text, size=14, weight=400, fill=INK, anchor="start", italic=False, maxw=None, lh=None, kind="label", src="", halo=False):
    """Text with its baseline at y; wraps at maxw. Returns the y of the last baseline."""
    lines = wrap(text, size, weight, maxw, italic) if maxw else [text]
    lh = lh or round(size * 1.28, 1)
    ELEM.append([eid, kind, text, src])
    attrs = f'data-el="{eid}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"'
    if italic:
        attrs += ' font-style="italic"'
    if halo:
        attrs += f' stroke="{PAPER}" stroke-width="3.2" paint-order="stroke" stroke-linejoin="round"'
    sp = "".join(f'<tspan x="{x:.1f}" y="{y + i * lh:.1f}">{html.escape(l)}</tspan>' for i, l in enumerate(lines))
    SV.append(f"<text {attrs}>{sp}</text>")
    return y + (len(lines) - 1) * lh


def nlines(text, size, weight, maxw, italic=False):
    return len(wrap(text, size, weight, maxw, italic))


# ------------------------------------------------------------------ geometry
NX0, NX1 = 382, 976           # node boxes
UX0, UX1 = M, 148             # USAID block
GX0, GX1 = 1040, 1148         # Gates block
FLAT0 = 196                   # USAID pipes run flat from here to the node
GFLAT1 = 986                  # Gates pipes run flat from the node to here
PX0, PX1 = 1176, W - M        # the right-hand panel: the foundation's side in words, the strip and the key
AMT_W = 110                    # amount columns inside a node
NAME_X = NX0 + AMT_W + 12
NAME_W = NX1 - AMT_W - 12 - NAME_X


def ribbon(x0, y0a, y0b, x1, y1a, y1b, fill, extra=""):
    xm = (x0 + x1) / 2
    return (f'<path d="M{x0:.1f},{y0a:.2f} C{xm:.1f},{y0a:.2f} {xm:.1f},{y1a:.2f} {x1:.1f},{y1a:.2f} L{x1:.1f},{y1b:.2f} '
            f'C{xm:.1f},{y1b:.2f} {xm:.1f},{y0b:.2f} {x0:.1f},{y0b:.2f} Z" fill="{fill}" {extra}/>')


def node_text_block(n, sub=False):
    """Lines of a node's middle column: (eid suffix, text, size, weight, italic, fill, kind, src)."""
    out = []
    out.append(("name", n["label"], 14.5 if not sub else 14, 700, False, INK, "node name", f"{n['id']}"))
    if n["activity"]:
        out.append(("act", '"' + n["activity"] + '"', 13, 400, True, MUTED, "activity (as printed)", f"{n['id']}.activity"))
    if n["id"] == "N_R0003":
        out.append(("gf", f"USAID: {money(v('N_R0003.usaid.R0003'))} on its own award, {money(v('N_R0003.usaid.R0001-C2'))} as the IBRD's part of the World Bank's trustee award",
                    13, 400, False, INK, "label", "N_R0003.usaid.R0003;N_R0003.usaid.R0001-C2"))
    if n["id"] == "N_R0007":
        out.append(("unicef", n["extra"][0], 13, 400, False, INK, "owner's required wording", "G1 (names as the list prints them)"))
    if n["id"] == "N_R0005":
        out.append(("tag", "an award of this organisation is named in the USAID Files", 13, 700, False, "#8A2A1A", "USAID Files tag",
                    "ORG_CATEGORY R0005 catalogue_awards_named_in_usaid_files 72061121LA00002"))
    if n["id"] == "N_OTHERS":
        out.append(("oth", "each below $1.5 billion of USAID obligations in these years", 13, 400, True, MUTED, "label", "nodes.json threshold"))
    return out


def text_h(lines, maxw):
    h = 0
    for _, t, sz, wt, it, *_r in lines:
        h += nlines(t, sz, wt, maxw, it) * round(sz * 1.28, 1)
    return h


def build():
    SV.clear(); ELEM.clear()
    y = M + 6
    T("kicker", M, y + 12, "USAID AND THE GATES FOUNDATION · THE ORGANISATIONS ON BOTH LISTS · WHO THEY ARE AND HOW THE GOVERNMENT FILED THE MONEY",
      13, 700, MUTED, kind="kicker")
    y += 50
    title = (f"USAID obligated {bn(v('W.usaid_total'))} billion in fiscal 2001 to 2025 to organisations that are also on the Gates Foundation's "
             f"list of committed grants. {bn(v('S.five_lines'))} billion of it, {v('S.five_share_pct')}%, sits in five lines: the World Food Programme, "
             f"the World Bank's three awards for Ukraine, the Global Fund, Gavi and UNICEF")
    y = T("title", M, y, title, 29, 800, INK, maxw=W - 2 * M, lh=35, kind="title", src="W.usaid_total;S.five_lines;S.five_share_pct") + 30
    sub = (f"{v('W.n_organisations')} organisations are on both lists, matched by name with place. The International Finance Corporation, one of them, is held out on both sides, "
           f"so {v('W.n_drawn')} are drawn. Left: USAID's prime assistance obligations as USAspending names the recipient, fiscal years 2001 to 2025, each pipe split by the "
           f"government's own US Category where its award number reaches ForeignAssistance.gov. Right: the Gates Foundation's list of committed grants "
           f"(grants dated 1994 to 2026; list updated Dec. 1, 2026), {bn(v('W.gates_total_drawn'))} billion committed to the same {v('W.n_drawn')}. "
           f"Both sides on one dollar scale; the two funders' dollars are never added. Named: every organisation with $1.5 billion or more of USAID obligations, and the World Bank as its channels.")
    y = T("subtitle", M, y, sub, 15, 400, MUTED, maxw=W - 2 * M, lh=20, kind="subtitle",
          src="W.n_organisations;W.n_drawn;W.gates_total_drawn") + 26

    # column heads
    T("head.usaid", NX0 + AMT_W, y, "USAID", 13, 700, INK, "end", kind="column head")
    T("head.usaid2", NX0 + AMT_W, y + 16, "obligated", 13, 700, INK, "end", kind="column head")
    T("head.mid", NAME_X, y, "Organisation, as the Gates list prints it;", 13, 700, INK, kind="column head")
    T("head.mid2", NAME_X, y + 16, "largest activity, as the government names it", 13, 400, INK, italic=True, kind="column head")
    T("head.gates", NX1 - 6, y, "Gates list,", 13, 700, INK, "end", kind="column head")
    T("head.gates2", NX1 - 6, y + 16, "committed", 13, 700, INK, "end", kind="column head")
    y += 28
    map_top = y

    # ---- node heights
    order = NJ["order"]
    wb_ids = [i for i in order if i.startswith("N_R0001-")]
    rest = [i for i in order if i not in wb_ids]
    PAD, GAP = 5, 7
    boxes = []  # (kind, ids, y0, y1, rows)
    yy = map_top
    # World Bank group: a header line and four sub-rows
    wb_head = "International Bank for Reconstruction and Development (World Bank), drawn only as its channels; its trustee award for the Global Fund is drawn into the Global Fund"
    hh = nlines(wb_head, 13, 700, NAME_W) * 16.6 + 6
    rows = []
    ry = yy + PAD + hh
    for i in wb_ids:
        n = NODES[i]
        lines = node_text_block(n, sub=True)
        th = text_h(lines, NAME_W)
        ph = float(n["usaid"]) / 1e9 * S_PER_B
        h = max(th + 4, ph + 2)
        rows.append((i, ry, ry + h, lines))
        ry += h + 2
    boxes.append(("wb", wb_ids, yy, ry + PAD - 2, rows, hh))
    yy = ry + PAD - 2 + GAP
    for i in rest:
        n = NODES[i]
        lines = node_text_block(n)
        th = text_h(lines, NAME_W)
        ph = sum(float(p["span"]) for p in n["pipes"]) / 1e9 * S_PER_B
        pg = float(n["gates"]) / 1e9 * S_PER_B
        h = max(th + 2 * PAD, ph + 4, pg + 4)
        boxes.append(("node", [i], yy, yy + h, [(i, yy + PAD, yy + h - PAD, lines)], 0))
        yy += h + GAP
    map_bot = yy - GAP

    # ---- USAID block and Gates block, centered on the map
    us_h = float(v("W.usaid_total")) / 1e9 * S_PER_B
    ga_h = float(v("W.gates_total_drawn")) / 1e9 * S_PER_B
    us_y0 = map_top + 60
    ga_y0 = map_top + 60
    BACK = []
    BACK.append(f'<rect x="{UX0}" y="{us_y0:.1f}" width="{UX1 - UX0}" height="{us_h:.1f}" fill="{INK}" rx="3"/>')
    BACK.append(f'<rect x="{GX0}" y="{ga_y0:.1f}" width="{GX1 - GX0}" height="{ga_h:.1f}" fill="#4A4741" rx="3"/>')

    # hatch pattern for the part not reached by award number
    DEFS = ('<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="7" height="7" fill="#FFFFFF"/><line x1="0" y1="0" x2="0" y2="7" stroke="#9C978D" stroke-width="2.2"/></pattern></defs>')

    # ---- USAID pipes
    cur = us_y0
    PIPES = []
    LABELS = []
    for kind, ids, y0, y1, rows, hh_ in boxes:
        for (i, ry0, ry1, lines) in rows:
            n = NODES[i]
            total_w = sum(float(p["span"]) for p in n["pipes"]) / 1e9 * S_PER_B
            ny = (ry0 + ry1) / 2 - total_w / 2
            for p in n["pipes"]:
                span = float(p["span"]); pw = span / 1e9 * S_PER_B
                found = min(float(p["found"]), span)
                fa = float(p["fa"])
                reached_w = pw * found / span if span else 0
                parts = dict((a, float(b)) for a, b in p["parts"])
                sy, ty = cur, ny
                for c in ORDER_CATS:
                    share = parts.get(c, 0) / fa if fa else 0
                    bw = reached_w * share
                    if bw <= 0:
                        continue
                    PIPES.append(ribbon(UX1, sy, sy + bw, FLAT0, ty, ty + bw, COL[c]))
                    PIPES.append(f'<rect x="{FLAT0 - 0.5}" y="{ty:.2f}" width="{NX0 - FLAT0 + 0.5}" height="{bw:.2f}" fill="{COL[c]}"/>')
                    if bw >= 15.5:
                        LABELS.append((i, p["row"], c, ty, bw))
                    sy += bw; ty += bw
                un = pw - reached_w
                if un > 0.05:
                    PIPES.append(ribbon(UX1, sy, sy + un, FLAT0, ty, ty + un, "url(#hatch)", 'stroke="#9C978D" stroke-width="0.4"'))
                    PIPES.append(f'<rect x="{FLAT0 - 0.5}" y="{ty:.2f}" width="{NX0 - FLAT0 + 0.5}" height="{un:.2f}" fill="url(#hatch)" stroke="#9C978D" stroke-width="0.4"/>')
                    if un >= 15.5:
                        LABELS.append((i, p["row"], "UNREACHED", ty, un))
                    sy += un; ty += un
                if p["label"] and pw >= 15:
                    LABELS.append((i, p["row"], "PIPE:" + p["label"], ny, pw))
                cur += pw
                ny += pw
    # ---- Gates pipes
    gcur = ga_y0
    for kind, ids, y0, y1, rows, hh_ in boxes:
        if kind == "wb":
            g = float(v("WB.gates"))
            cy = y0 + hh_ / 2 + 4
        else:
            g = float(NODES[ids[0]]["gates"])
            cy = (y0 + y1) / 2
        gw = max(g / 1e9 * S_PER_B, 1.0)
        PIPES.append(ribbon(GFLAT1, cy - gw / 2, cy + gw / 2, GX0, gcur, gcur + g / 1e9 * S_PER_B, GATES, 'fill-opacity="0.75"'))
        PIPES.append(f'<rect x="{NX1}" y="{cy - gw / 2:.2f}" width="{GFLAT1 - NX1 + 0.5}" height="{gw:.2f}" fill="{GATES}" fill-opacity="0.75"/>')
        gcur += g / 1e9 * S_PER_B

    # ---- node boxes and their text
    NB = []
    for kind, ids, y0, y1, rows, hh_ in boxes:
        NB.append(f'<rect data-node="{"WB" if kind == "wb" else ids[0]}" x="{NX0}" y="{y0:.1f}" width="{NX1 - NX0}" height="{y1 - y0:.1f}" '
                  f'fill="#FFFFFF" stroke="{RULE}" stroke-width="1" rx="3"/>')
    SV.extend([DEFS] + BACK + PIPES + NB)
    big = {"N_R0003", "N_R0004", "N_R0009"}
    for kind, ids, y0, y1, rows, hh_ in boxes:
        if kind == "wb":
            T("WB.head", NAME_X, y0 + PAD + 12, wb_head, 13, 700, INK, maxw=NAME_W, lh=16.6, kind="group head")
            T("WB.gates", NX1 - 6, y0 + PAD + 13, money(v("WB.gates")), 15, 800, INK, "end", kind="amount", src="WB.gates")
            T("WB.gates.note", NX1 - 6, y0 + PAD + 29, "to the Bank", 13, 400, MUTED, "end", kind="label")
        for (i, ry0, ry1, lines) in rows:
            n = NODES[i]
            th = text_h(lines, NAME_W)
            ty = (ry0 + ry1) / 2 - th / 2 + 11
            amt_y = (ry0 + ry1) / 2 + 5
            if kind != "wb":
                amt_y -= 7
                T(f"{i}.reached", NX0 + AMT_W, amt_y + 17, f"{n['reached_pct']}% reached", 13, 400, MUTED, "end", kind="reached share",
                  src=f"{i}.reached_pct")
            T(f"{i}.usaid", NX0 + AMT_W, amt_y, money(n["usaid"]), 15, 800, INK, "end", kind="amount",
              src=";".join(f"{i}.usaid" + (("." + p["row"]) if len(n["pipes"]) > 1 else "") for p in n["pipes"]))
            if n["gates"] is not None:
                T(f"{i}.gates", NX1 - 6, amt_y, money(n["gates"]), 15, 800, "#8A2A1A" if i in big else INK, "end", kind="amount", src=f"{i}.gates")
            for suf, t, sz, wt, it, fill, k, src in lines:
                ty = T(f"{i}.{suf}", NAME_X, ty, t, sz, wt, fill, italic=it, maxw=NAME_W, kind=k, src=src) + round(sz * 1.28, 1)
    # category labels in the flat part of the pipes
    done = set()
    for (i, row, c, ty, bw) in LABELS:
        if c.startswith("PIPE:"):
            continue
        if c == "UNREACHED":
            text, fill = "not reached by award number", INK
        elif c == "Economic Development: Macroeconomic Foundation for Growth":
            text, fill = "Macroeconomic Foundation for Growth", "#FFFFFF"
        else:
            text, fill = c, TEXT_ON[c]
        maxw = NX0 - FLAT0 - 16
        nl = nlines(text, 13, 600, maxw)
        if nl * 16 + 2 > bw:
            continue
        eid = f"pipe.{i}.{row}.{c}"
        T(eid, FLAT0 + 8, ty + bw / 2 - (nl * 16) / 2 + 12, text, 13, 600, fill, maxw=maxw, lh=16, kind="pipe label",
          halo=(c == "UNREACHED"))
    # pipe labels for the Global Fund's two pipes (left of the flat part, on the ribbon)
    # USAID block text
    T("usaid.name", UX0 + 10, us_y0 + 26, "USAID", 21, 800, "#FFFFFF", kind="block")
    T("usaid.total", UX0 + 10, us_y0 + 50, bn(v("W.usaid_total")) + "B", 17, 800, "#FFFFFF", kind="amount", src="W.usaid_total")
    T("usaid.what", UX0 + 10, us_y0 + 70, "obligated,", 13, 400, "#FFFFFF", kind="block")
    T("usaid.what2", UX0 + 10, us_y0 + 86, "fiscal years", 13, 400, "#FFFFFF", kind="block")
    T("usaid.what3", UX0 + 10, us_y0 + 102, "2001 to 2025", 13, 400, "#FFFFFF", kind="block")
    T("gates.name", GX0 + 8, ga_y0 + 22, "Gates", 15, 800, "#FFFFFF", kind="block")
    T("gates.name2", GX0 + 8, ga_y0 + 40, "Foundation", 15, 800, "#FFFFFF", kind="block")
    T("gates.total", GX0 + 8, ga_y0 + 62, bn(v("W.gates_total_drawn")) + "B", 17, 800, "#FFFFFF", kind="amount", src="W.gates_total_drawn")
    T("gates.what", GX0 + 8, ga_y0 + 80, "committed,", 13, 400, "#FFFFFF", kind="block")
    T("gates.what2", GX0 + 8, ga_y0 + 96, "grants dated", 13, 400, "#FFFFFF", kind="block")
    T("gates.what3", GX0 + 8, ga_y0 + 112, "1994 to 2026", 13, 400, "#FFFFFF", kind="block")
    # the right-hand note on where the foundation's side sits
    l1, l2, l3 = (REC["S.largest_gates_1"]["value"].split("|"), REC["S.largest_gates_2"]["value"].split("|"), REC["S.largest_gates_3"]["value"].split("|"))
    gnote = (f"Largest commitments among those named: {l1[0]} {money(l1[1])}, {l2[0]} {money(l2[1])}, {l3[0]} {money(l3[1])} (in red). "
             f"Nearest the USAID figure in size among those named: GAVI Alliance and the World Health Organization; the World Health Organization is the one named "
             f"line where the list commits more than USAID obligated. {v('S.others_gates_share_pct')}% of the foundation's side is in the other "
             f"{NJ['n_others']} organisations.")
    gy = T("gates.note", PX0, ga_y0 + 14, gnote, 13, 400, INK, maxw=PX1 - PX0, lh=16.6, kind="note",
           src="S.largest_gates_1;S.largest_gates_2;S.largest_gates_3;S.nearest_1;S.nearest_2;S.others_gates_share_pct")
    unote = (f"{bn(v('S.five_lines'))}B, {v('S.five_share_pct')}%, is in five lines: the World Food Programme, the World Bank's Ukraine line, the Global Fund "
             f"(both pipes), GAVI Alliance and UNICEF Headquarters.")
    T("usaid.note", UX0, us_y0 + us_h + 24, unote, 13, 400, INK, maxw=UX1 - UX0, lh=16.6, kind="note", src="S.five_lines;S.five_share_pct")

    # ---- the strip (in the panel): the reached money by category, beside all USAID-managed obligations
    y = gy + 44
    SV.append(f'<line x1="{PX0}" y1="{y - 24}" x2="{PX1}" y2="{y - 24}" stroke="{RULE}" stroke-width="1"/>')
    y = T("strip.title", PX0, y, "How the government filed the money, by its own US Category: the reached part of these organisations' obligations beside all of USAID's",
          15, 800, INK, maxw=PX1 - PX0, lh=19, kind="strip title") + 28
    BX0, BX1 = PX0, PX1
    strip_rows = [("shared_848", f"These {v('W.n_drawn')} organisations, reached part: {bn(v('T.shared_848.TOTAL reached by award number.usd'))} billion"),
                  ("all_usaid_managed", f"All obligations for activities USAID managed, same years: {bn(v('T.all_usaid_managed.TOTAL.usd'))} billion")]
    for gi, (g, lab) in enumerate(strip_rows):
        y = T(f"strip.{g}.label", PX0, y, lab, 13, 700 if gi == 0 else 400, INK, maxw=PX1 - PX0, lh=16, kind="strip label",
              src=f"T.{g}." + ("TOTAL reached by award number" if gi == 0 else "TOTAL") + ".usd") + 6
        rows_ = {r[0]: r for r in NJ["strip"][g]}
        tot = D(rows_["TOTAL reached by award number" if g == "shared_848" else "TOTAL"][1])
        mfg = D(rows_["Macroeconomic Foundation for Growth (budget support to governments)"][1])
        x = BX0
        for c in ORDER_CATS:
            if c == "Economic Development: Macroeconomic Foundation for Growth":
                val = mfg
                pct = rows_["Macroeconomic Foundation for Growth (budget support to governments)"][2]
            elif c == "Economic Development":
                val = D(rows_["Economic Development"][1]) - mfg
                pct = None
            else:
                val = D(rows_[c][1])
                pct = rows_[c][2]
            wpx = float(val / tot) * (BX1 - BX0)
            if wpx <= 0:
                continue
            SV.append(f'<rect x="{x:.2f}" y="{y:.1f}" width="{wpx:.2f}" height="28" fill="{COL[c]}"/>')
            if pct is not None:
                lab_ = f"{pct}%"
                if tw(lab_, 13, 700) + 7 < wpx:
                    T(f"strip.{g}.{c}", x + 3, y + 19, lab_, 13, 700, TEXT_ON[c], kind="strip value", src=f"T.{g}." +
                      ("Macroeconomic Foundation for Growth (budget support to governments)" if c.startswith("Economic Development:") else c))
            x += wpx
        y += 28 + 22
    # the key: all nine categories named, with both shares
    y += 4
    y = T("key.title", PX0, y, "Key: share of the reached money of these organisations · share of all USAID-managed obligations", 13, 700, INK,
          maxw=PX1 - PX0, lh=16, kind="key") + 24
    sh = {r[0]: r[2] for r in NJ["strip"]["shared_848"]}
    al = {r[0]: r[2] for r in NJ["strip"]["all_usaid_managed"]}
    keys = []
    for c in ORDER_CATS:
        if c == "Economic Development":
            keys.append((c, f"Economic Development {sh[c]}% · {al[c]}% (the whole category, both shades)", f"T.shared_848.{c};T.all_usaid_managed.{c}"))
        elif c.startswith("Economic Development:"):
            m = "Macroeconomic Foundation for Growth (budget support to governments)"
            keys.append((c, f"of it, Macroeconomic Foundation for Growth {sh[m]}% · {al[m]}%", f"T.shared_848.{m};T.all_usaid_managed.{m}"))
        elif c == "Program Support":
            keys.append((c, f"Program Support (USAID's administrative costs, monitoring and evaluation) {sh[c]}% · {al[c]}%", f"T.shared_848.{c};T.all_usaid_managed.{c}"))
        else:
            keys.append((c, f"{c} {sh[c]}% · {al[c]}%", f"T.shared_848.{c};T.all_usaid_managed.{c}"))
    keys.append(("UNREACHED", "not reached by award number (pipes only; never a category); under each USAID amount, the share reached", ""))
    keys.append(("GATES", "Gates Foundation, committed (one color)", ""))
    keys.append(("REDAMT", "red amount: the three largest commitments among those named", "S.largest_gates_1;S.largest_gates_2;S.largest_gates_3"))
    for c, t, src in keys:
        fill = "url(#hatch)" if c == "UNREACHED" else (GATES if c == "GATES" else ("#8A2A1A" if c == "REDAMT" else COL[c]))
        SV.append(f'<rect x="{PX0}" y="{y - 11}" width="16" height="14" fill="{fill}" stroke="#9C978D" stroke-width="0.4"/>')
        y = T(f"key.{c}", PX0 + 22, y, t, 13, 400, INK, maxw=PX1 - PX0 - 22, lh=16, kind="key", src=src) + 22
    y += 26

    # ---- the foot: the owners' required sentences, each once
    SV.append(f'<line x1="{PX0}" y1="{y - 22}" x2="{PX1}" y2="{y - 22}" stroke="{RULE}" stroke-width="1"/>')
    F = foot_sentences()
    CW = PX1 - PX0
    cols = [F]
    ends = []
    for ci, col in enumerate(cols):
        yy_ = y
        for eid, t, src in col:
            yy_ = T(eid, PX0, yy_, t, 13, 400, MUTED, maxw=CW, lh=16.2, kind="foot", src=src) + 20
        ends.append(yy_)
    H = int(max(max(ends), map_bot + 20, us_y0 + us_h + 150) + 10)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{html.escape(FONT)}">'
           f'<rect width="{W}" height="{H}" fill="{PAPER}"/>' + "".join(SV) + "</svg>")
    doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>trace map</title><style>html,body{{margin:0;padding:0;background:{PAPER}}}'
           f'svg{{display:block}}</style></head><body>{svg}</body></html>')
    lay = dict(H=H, map_top=map_top, map_bot=map_bot, us_y0=us_y0, us_h=us_h, ga_y0=ga_y0, ga_h=ga_h, s_per_b=S_PER_B,
               boxes=[[k, ids, y0, y1] for k, ids, y0, y1, *_ in boxes])
    return doc, H, lay


def foot_sentences():
    return [
        ("foot.owner5", "Categories are the U.S. government's own: ForeignAssistance.gov labels each activity with a US Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: money committed for activities USAID managed, fiscal years 2001 to 2025, in the dollars of each year (not adjusted for inflation), from the file the site built on September 2, 2026.", "LIMITS.md (required sentence)"),
        ("foot.withheld", f"The government withholds the partner's name for {v('T.withheld_pct')}% of these dollars.", "T.withheld_pct"),
        ("foot.joined", f"Joined by award number: {v('T.reached_pct')}% of the shared organisations' USAspending obligations of fiscal years 2001 to 2025.", "T.reached_pct"),
        ("foot.oblig", "An obligation is a commitment in USAID's books, not a payment; the foundation's amounts are commitments, not payments.", "LIMITS.md"),
        ("foot.twofunders", "Two funders giving to the same organisation does not mean either paid the other, and none of these records shows what any organisation did with either sum.", "LIMITS.md"),
        ("foot.records", f"Pipe widths are USAspending's prime obligations (net of de-obligations; subawards never added; contracts not shown). Colors split each pipe's reached part by the shares of ForeignAssistance.gov's obligations on the same award numbers ({bn(v('T.shared_848.TOTAL reached by award number.usd'))} billion there against USAspending's {bn(v('T.usas_found'))} billion on the awards found): the two records differ in kind. For some organisations they differ widely: Catholic Relief Services $5.86 billion in ForeignAssistance.gov against $3.89 billion in USAspending on the awards found.", "T.shared_848.TOTAL reached by award number.usd;T.usas_found;N_R0006.fa;N_R0006.found"),
        ("foot.titleii", "The government's two records do not agree award by award. ForeignAssistance.gov lists food-aid lines named 'Title II' under the same award numbers, which USAspending's award records do not carry. So for food-aid organisations its sums run higher.", "LIMITS.md; AUDIT.md (the two records)"),
        ("foot.floor", "Each organisation's USAID figure is a floor: USAspending prints some of its awards under names or countries the match did not cover (Gavi $0.17 billion).", "LIMITS.md; AUDIT.md (floors)"),
        ("foot.years", "USAID: fiscal years 2001 to 2025. Gates Foundation: grants dated 1994 to 2026 (its list as updated Dec. 1, 2026); $851,403,951 of the 848 organisations' committed total is dated before October 2000. A grant is dated by the month it was committed.", "G1; record/inputs/GATES_GRANTEES_848.tsv"),
        ("foot.ifc", f"The International Finance Corporation, on both lists, is held out on both sides: its USAspending figure carries other funds' money. With it the foundation's side is {bn(v('W.gates_total_848'))} billion.", "W.gates_total_848"),
        ("foot.names", "Each foundation amount is committed to the name as the list prints it; Mercy Corps is on the list as \"Prosper Global\". The list prints some bodies apart, never added to the named row: a further $1.14 billion under \"The GAVI Campaign\", a separate body; $1.41 billion to 13 of the World Health Organization's country and regional offices; $155.2 million to \"FHI Solutions LLC\". Two more are on both lists themselves and are counted among the other 827: the \"International Development Association\" ($216.7 million) and the United States Fund for UNICEF ($2.14 billion).", "G1 (names as the list prints them)"),
        ("foot.files", f"Tag: the USAID Files print an award number of Family Health International (72061121LA00002) on the data sheet of an activity the catalogue lists (Open Spaces, Zambia; \"Disinformation Activity Data Sheet\", p. 101); the award is ${D(v('N_R0005.tag_award_usd')) / D(10**6):.1f} million on USAspending; the tag says nothing of its other awards, and the award is not summed.", "N_R0005.tag_award_usd;D1"),
        ("foot.621", "The post this figure follows counts 621 organisations. Matched here by name with place: 848, a floor.", "X1; W.n_organisations"),
        ("foot.src", "Sources: USAspending.gov assistance award files (USAID); ForeignAssistance.gov, the complete file built September 2, 2026; the Gates Foundation's Committed Grants Database, updated Dec. 1, 2026. Matched by name with place and counted by script.", ""),
    ]


def main():
    global _page
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--disable-crash-reporter"],
                               env={"HOME": f"{OUT}/chromehome"})  # system Google Chrome (CHROME= another path)
        _page = br.new_page(viewport={"width": W, "height": 1200})
        _page.set_content(f'<html><body style="margin:0;font-family:{FONT}"></body></html>')
        _page.wait_for_timeout(300)
        doc, H, lay = build()
        scale = min(3600 / H, 5200 / W)
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=scale)
        tmp = f"{OUT}/figure.html.new"
        open(tmp, "w", encoding="utf-8").write(doc)
        os.replace(tmp, f"{OUT}/figure.html")
        pg.set_content(doc)
        pg.wait_for_timeout(600)
        boxes = pg.evaluate("""() => Array.from(document.querySelectorAll('text[data-el] tspan')).map(t => {
            const b = t.getBoundingClientRect(); return [t.parentNode.getAttribute('data-el'), b.x, b.y, b.width, b.height,
            parseFloat(t.parentNode.getAttribute('font-size'))]; })""")
        nodes = pg.evaluate("""() => Array.from(document.querySelectorAll('rect[data-node]')).map(t => {
            const b = t.getBoundingClientRect(); return [t.getAttribute('data-node'), b.x, b.y, b.width, b.height]; })""")
        fonts = pg.evaluate("() => document.fonts.check('16px Inter')")
        pg.screenshot(path=f"{OUT}/figure.png.new.png", full_page=True)
        br.close()
    os.replace(f"{OUT}/figure.png.new.png", f"{OUT}/figure.png")
    im = Image.open(f"{OUT}/figure.png")
    for wpx in (1600, 1200, 560):
        im.resize((wpx, round(im.height * wpx / im.width)), Image.LANCZOS).save(f"{OUT}/figure_{wpx}.png.new.png")
        os.replace(f"{OUT}/figure_{wpx}.png.new.png", f"{OUT}/figure_{wpx}.png")
    lay["text_boxes"] = boxes
    lay["node_boxes"] = nodes
    lay["W"] = W
    lay["png"] = list(im.size)
    lay["inter_font"] = fonts
    tmp = f"{OUT}/layout.json.new"
    json.dump(lay, open(tmp, "w"))
    os.replace(tmp, f"{OUT}/layout.json")
    tmp = f"{OUT}/elements.tsv.new"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["element_id", "kind", "text", "source"])
        w.writerows(ELEM)
    os.replace(tmp, f"{OUT}/elements.tsv")
    # quick self-report: overlaps between different elements, and the smallest size at 1600 wide
    probs = []
    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            A, B = boxes[a], boxes[b]
            if A[0] == B[0]:
                continue
            ox = min(A[1] + A[3], B[1] + B[3]) - max(A[1], B[1])
            oy = min(A[2] + A[4], B[2] + B[4]) - max(A[2], B[2])
            if ox > 0.5 and oy > 2:
                probs.append(f"overlap {A[0]} / {B[0]}")
    for e in boxes:
        if e[1] < M - 2 or e[1] + e[3] > W - M + 2:
            probs.append(f"outside {e[0]}")
    print("png", im.size, "H", H, "scale", round(scale, 3), "inter", fonts, "elements", len(ELEM), "text boxes", len(boxes))
    print("min font at 1600 wide:", min(e[5] for e in boxes) * 1600 / W)
    print("problems:", len(probs))
    for p_ in probs[:40]:
        print(" ", p_)


if __name__ == "__main__":
    main()

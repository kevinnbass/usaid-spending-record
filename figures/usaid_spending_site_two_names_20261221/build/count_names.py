"""What the card says, read from the two saved award pages, the crop list and nothing else."""
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
import json

PAGES = {"72012118CA00001": ("record/ASST_NON_72012118CA00001_072.json", "5b6306d39eec91c8d48327f1ca88c7ad3a2edf867194e8f9ab95262ff07bfe3a"),
         "72012120C00003": ("record/CONT_AWD_72012120C00003_7200_-NONE-_-NONE-.json", "31352f2de5ddf3aa053988a9208416cb4a63e5b9168fd5fd6daeb9fef50aa1cd")}
WHERE = {"72012118CA00001": "in its grant notice, April 2019", "72012120C00003": "in its tender, January 2021"}       # sources P1 and P2


def need(ok, why):
    if not ok:
        raise ValueError(why)


def awards(read):
    """Each award as USAspending.gov's service returned it on December 7, 2026."""
    out = []
    for number, (name, pin) in PAGES.items():
        data = read(name)
        need(sha256(data).hexdigest() == pin, "not the saved award page " + number)
        page = json.loads(data, parse_float=Decimal, parse_int=Decimal)
        need((page.get("fain") or page.get("piid")) == number, "a page of another award")
        out.append(dict(award=number, site=page["recipient"]["recipient_name"], committed=page["total_obligation"], paid_out=page["total_account_outlay"]))
    return out


def spec(pages, crops):
    million = lambda v: f"${(v / 10**6).quantize(Decimal('.1'), ROUND_HALF_UP)} million"
    rows = []
    for a in sorted(pages, key=lambda a: -a["committed"]):
        cut = {c["what"]: c for c in crops if c["award_number"] == a["award"]}
        need(list(cut) == ["award number", "partner", "type of activity"] and cut["award number"]["words"] == a["award"], "the crops of an award")
        name = cut["partner"]["words"].rstrip(",")
        need(name.upper() not in a["site"].upper(), "the site prints the name")
        need(a["paid_out"] < a["committed"], "all of it is paid out")
        page = cut["partner"]["page"]

        def share(c):
            left, right = float(c["left_pt"]), float(c["right_pt"])
            return [(float(c[k]) - left) / (right - left) for k in ("mark_left_pt", "mark_right_pt")] if c["mark_left_pt"] else None
        rows.append(dict(amount=million(a["committed"]), amount_label="committed", site_label="USAspending.gov says", site_words=a["site"], name_label="The name", name=name,
                         where=WHERE[a["award"]], sheet=f"USAID’s own “Disinformation Activity Data Sheet”, page {page}" if not rows else f"The same sheet, page {page}",
                         crops=[dict(file=c["file"], mark=share(c)) for c in cut.values()]))
    return dict(name="Names left off the spending site", measure="USAID money committed to media work in Ukraine, two awards", principle="Committed, not all paid.",
                source="USAspending.gov, read Dec. 7, 2026. USAID Files.", rows=rows)


def alt(s, crops):
    """The card in words, for readers who cannot see it."""
    out = [f"{s['name']}. {s['measure']}.", "Two awards, one above the other. For each: the money, what the government's spending site prints as the recipient, the name, and three marked "
           "cuts from USAID's own sheet with the award number, the partner and the type of activity."]
    for r in s["rows"]:
        words = {c["file"]: c["words"].rstrip(",") for c in crops}
        out.append(f"{r['amount']} {r['amount_label']}. {r['site_label']} \"{r['site_words']}\". The name: {r['name']}, printed {r['where']}. {r['sheet']}: "
                   + ", ".join(words[c["file"]] for c in r["crops"]) + ". What follows the partner's name in that field is blacked out on the sheet.")
    return ("\n\n".join([*out, f"{s['principle']} {s['source']}"]) + "\n").encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()

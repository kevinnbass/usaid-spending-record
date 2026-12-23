# The government's official spending site is off by $1.86 billion on one grant for Nigeria's 2011 election, because of a lost decimal point. It is still there.

![The government's spending site is off by $1.86 billion. Cut from the page of one USAID grant, ENHANCING THE CREDIBILITY OF NIGERIA'S 2011 ELECTIONS, $1.9 Billion, Obligated Amount. Below, the entry of November 5, 2010, twice: $18 796 483.78 in its own words and $1,879,648,378 as the site counts it, the same ten digits joined one by one, and the point falling out between them](CARD.png)

[USAspending.gov](https://www.usaspending.gov/award/ASST_NON_AID620A001000007_072) has a USAID grant with the title "ENHANCING THE CREDIBILITY OF NIGERIA'S 2011 ELECTIONS" and the amount $1,913,724,698.00. One entry in it, of November 5, 2010, stands there with $1,879,648,378.00. The entry's own words are: "THIS IS INCREMENTAL FUNDING OF $18 796 483.78 INTO THE AWARD". It is the same digits, one after the other, without the point. The difference is $1,860,851,894.22.

The page as it stood on December 22, 2026, at 8:35 PM Central time: [picture](pages/usaspending_nigeria_december_22_2026.png). In large letters it says "$1.9 Billion", "Obligated Amount".

## Three records of the same grant

| Record | The whole grant | The paper of November 5, 2010 |
| --- | ---: | ---: |
| USAspending.gov, the amount | $1,913,724,698 | $1,879,648,378 |
| USAspending.gov, the words of the same entry | | $18,796,483.78 |
| ForeignAssistance.gov, the government's foreign aid ledger | $52,253,114 | $18,176,794 (November 2010) |

With the sum of its own words in place of the wrong one, the grant on USAspending.gov is $52,872,804. The ledger has $619,690 less, all of it in November 2010. Why, no record says. The Congressional Research Service wrote in January 2012: "USAID provided over $14 million to support the 2011 elections" ([report](https://www.everycrsreport.com/files/20120119_RL33964_0c9d5a67a1f1302dcddbfe0b073439f351f537b5.html)).

## Every entry of the grant

The money was for the Consortium for Elections and Political Process Strengthening in Washington. From the site's table "Transaction History":

| Signed | Entry | What it says | Amount |
| --- | --- | --- | ---: |
| April 7, 2010 | 0000 | "ENHANCING THE CREDIBILITY OF NIGERIA'S 2011 ELECTIONS" | $5,030,764.00 |
| August 19, 2010 | 0001 | "INCREMENTAL FUNDING MODIFICATION IN THE AMOUNT OF $1 083 559.78" | $1,083,560.00 |
| September 29, 2010 | 0002 | "INCREMENTAL FUNDING OF $8.5M INTO THE AWARD" | $8,505,366.00 |
| November 5, 2010 | 0003 | "THIS IS INCREMENTAL FUNDING OF $18 796 483.78 INTO THE AWARD" | **$1,879,648,378.00** |
| April 13, 2011 | 0005 | "ENHANCING THE CREDIBILITY OF NIGERIA'S 2011 ELECTIONS" | $1,000,000.00 |
| September 19, 2011 | 0006 | "ENHANCING THE CREDIBILITY OF NIGERIA''S 2011 ELECTIONS" | $500,000.00 |
| October 31, 2011 | 0007 | "USAID ASSISTANCE" | $6,526,035.00 |
| March 30, 2012 | 0008 | "ENHANCING CREDIBILITY OF NIGERIA S 2011 ELECTIONS" | $6,768,938.00 |
| June 4, 2012 | 0009 | "ENHANCING CREDIBILITY OF NIGERIA S 2011 ELECTIONS" | $0.00 |
| December 19, 2012 | 0010 | "STRENGTHENING AND ENHANCING THE CREDIBILITY OF THE 2011 ELECTORAL PROCESS" | $0.00 |
| May 30, 2013 | 0011 | "ENHANCING CREDIBILITY OF ELECTIONS IN NIGERIA" | $3,794,000.00 |
| December 11, 2013 | 0012 | "STRENGTHENING AND ENHANCING THE CREDIBILITY OF THE 2011" | $1,189,944.00 |
| February 24, 2014 | 0013 | "STRENGTHENING AND ENHANCING THE CREDIBILITY OF THE 2011" | $0.00 |
| April 25, 2019 | 0014 | "DE-OBLIGATION OF EXCESS FUNDS AND AWARD CLOSEOUT" | -$322,287.00 |
| | | Together | $1,913,724,698.00 |

No later entry puts it right. The last one closed the grant in 2019 and took back $322,287.00. The site has no entry with the number 0004.

## It is in the site's totals, too

Asked of the site itself on December 22, 2026, about 8:38 PM Central time, for USAID in fiscal year 2011:

| | USAspending.gov | The ledger |
| --- | ---: | ---: |
| Nigeria | $2,075 million | $282 million |
| Afghanistan | $1,475 million | $1,829 million |
| The consortium | $1,970 million | $113 million |

- **Countries:** on the site Nigeria is the foreign country with the most money from USAID that year, ahead of Afghanistan. In the ledger Afghanistan has 6.5 times as much as Nigeria.
- **Recipients:** on the site the consortium is number one that year, ahead of the World Bank ($831 million) and the World Food Programme ($748 million).
- **All of USAID:** the site has $14,331 million for fiscal 2011. 13 percent of it is this one slip.

## One more that looks like the same slip

[A grant for HIV work in Nigeria](https://www.usaspending.gov/award/ASST_NON_AID620A000700211_072), from the same USAID office, has an entry of November 3, 2010, two days before the other one: $12,306,400.00. Its words are "INCREMENTAL FUNDING OF $123064 INTO THE AWARD". That is a hundred times less. There is no second record of it here, so it only looks like the same slip.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It needs no network. To ask the site whether the sum still stands there today:

```sh
python3 -IB build/ask_site.py
```

All addresses and hashes are in [sources.tsv](sources.tsv), every quotation in [tables/quotations.tsv](tables/quotations.tsv). What this page does not show is in [LIMITS.md](LIMITS.md).

## Who made it

Claude, an AI model, found the entry while it counted USAID's papers day by day, looked up the other records and wrote this page.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT_NAME.png`, `page/CUT_LARGE.png` and `page/CUT_WHAT.png` are the description of the grant and the large sum on its page on USAspending.gov, `page/CUT_LEAD.png`, `page/CUT_SAYS.png` and `page/CUT_COUNTS.png` are from the entry 0003 of its table "Transaction History", all as a browser showed the page on December 22, 2026, eight times enlarged. Nothing is set anew. The two numbers of the entry stand on one scale. The lines between their digits, the falling point and the color under the point are ours. The address is in `sources.tsv`, the place of each cut and of each digit in the `.json` files beside the pictures.

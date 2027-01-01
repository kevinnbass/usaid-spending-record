# At USAID, 207 people gave to the Biden, then Harris campaign. Four gave to Trump's

**In the 2024 election, 207 people who wrote USAID as their employer gave to the Biden, then Harris campaign or its joint funds, and 4 gave to Trump's. In 2020 it was 227 to 13. In 2016 it was 142 to 0. At the ten largest American groups that USAID's spending file names, it was 317 to 6 in 2024.**

![Dots and bars: 207 givers to Biden, then Harris and 4 to Trump at USAID in 2024, beside other years and employers](CARD.png)

| USAID staff who gave | To the Democrat | To Trump | Only people with $200 or more |
|---|---:|---:|---:|
| 2016, Hillary Clinton | 142 | 0 | 110 to 0 |
| 2020, Joe Biden | 227 | 13 | 175 to 11 |
| 2024, Joe Biden, then Kamala Harris | 207 | 4 | 174 to 3 |

These are gifts, not votes. They are legal: a federal employee "may make a political contribution" (5 CFR 734.208). The people gave their own money. The government's staff file shows 4,675 employees at USAID in March 2024; most of them gave nothing that stands in this count.

## The ten largest American groups in USAID's file
| Group | Committed, 2001 to 2025 | Givers in 2024, Biden, then Harris to Trump |
|---|---:|---:|
| Chemonics | $10.39 billion | 35 to 1 |
| Catholic Relief Services | $8.18 billion | 14 to 0 |
| FHI 360 | $7.99 billion | 58 to 1 |
| DAI (Development Alternatives) | $7.30 billion | 35 to 0 |
| JSI (John Snow) | $6.20 billion | 28 to 0 |
| Abt Associates | $5.18 billion | 41 to 1 |
| RTI International | $4.83 billion | 87 to 3 |
| Partnership for Supply Chain Management | $3.97 billion | 1 to 0 |
| Management Sciences for Health | $3.20 billion | 6 to 0 |
| CARE | $3.14 billion | 13 to 0 |
| **All ten, each person once** | **$60.37 billion** | **317 to 6** |

The money is committed, not paid. With every American name of $1 billion or more in the file, 38 of them with $113.9 billion, the count is 1,220 to 109. Johns Hopkins, Tetra Tech and Bechtel are in that longer list, and they are more mixed.

## The same count at other employers, 2024
| Who gave | To Biden, then Harris | To Trump | To Biden, then Harris, of 100 |
|---|---:|---:|---:|
| USAID | 207 | 4 | 98 |
| State Department | 711 | 57 | 93 |
| All federal agencies together | 16,718 | 6,234 | 73 |
| Postal Service | 741 | 833 | 47 |
| All donors who named an employer | 543,229 | 225,441 | 71 |

At 43 of the 47 agencies in the table more people gave to Biden, then Harris. At four it was Trump: the Postal Service, the Marine Corps, the Bureau of Prisons, and Border Patrol, Customs and ICE. The Peace Corps (49 to 0) and the consumer bureau CFPB (70 to 1) are as one-sided as USAID. All 47 are in `tables/3_federal_agencies_2024.tsv`.

## What came after
On July 1, 2025, Secretary of State Marco Rubio wrote: "As of July 1st, USAID will officially cease to implement foreign assistance." The programs that fit the administration's policies went to the State Department.

## How it was counted
- **The file:** the FEC's "Contributions by individuals" for the elections of 2016, 2020 and 2024, read in our database copy.
- **Who counts:** everybody who wrote USAID or its full name as employer. Retired and former staff are out. Each person counts once for each election.
- **What counts:** gifts to the candidate's campaign and its joint funds, sent directly or through ActBlue and WinRed. Gifts to parties, super PACs and other candidates are out, and so are refunds.
- **Counted three times,** by three separate programs: 207 to 4 each time. With people told apart by last name, first initial and ZIP code it is 217 to 4.

## How to check
- `python3 build/count.py --check` makes the tables again from `sources/`, tests every number of the post and the card, and stops on any change.
- `python3 build/count_from_fec.py 2024 itcont.txt` counts USAID, the ten groups, the Postal Service and the State Department from the FEC's own bulk file. It prints totals, never a person. Its simpler employer patterns give 714 to 56 for the State Department and 750 to 836 for the Postal Service, where the table has 711 to 57 and 741 to 833.
- `python3 build/draw.py` draws the card (needs Pillow).

`sources.tsv` has the addresses, the days and the checksums. No giver is named or described anywhere on this page. What speaks against a big reading: [LIMITS.md](LIMITS.md).

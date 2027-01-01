# USAID suspended a contractor, then committed $30 million more to it

**In November 2023 USAID suspended the contractor Vistant. Its notice said that Vistant and its owner "were involved in a procurement misconduct scheme." Twelve weeks later the suspension was lifted. From January 31, 2024 to January 19, 2025 USAID committed $30,378,251.62 more to the company, after subtracting what it took back. On June 12, 2025 Vistant admitted a conspiracy to bribe a USAID official.**

![A passage of a court ruling with the words "were involved in a procurement misconduct scheme" marked, above a bar of $30.4 million: $24.4 million on contracts and orders Vistant already had, $6.0 million on 41 new orders](CARD.png)

Vistant is the business name of PM Consulting Group LLC. In the spending record it stands under the second name.

## The money
| Committed January 31, 2024 to January 19, 2025 | Actions | Awards | Dollars |
|---|---|---|---|
| On contracts and orders signed before the suspension was lifted | 116 | 70 | $24,400,194.19 |
| On orders signed after it | 65 | 41 | $5,978,057.43 |
| Together | 181 | 111 | $30,378,251.62 |

Committed is not paid. Most of the money was for work that Vistant had won earlier. The two largest contracts are of 2019 and 2022, $7.5 million each.

![A line of the dollars USAID committed to Vistant since November 7, 2023: flat during the twelve weeks of the suspension, then up to $30.4 million by January 2025](CARD_2.png)

## The days
| Day | What happened | Record |
|---|---|---|
| November 7, 2023 | The suspension takes effect | ruling, p. 5 |
| November 9, 2023 | USAID publishes it, and on the same day tells a joint venture that it is "an apparently successful [o]fferor" | ruling, p. 5 |
| November 13, 2023 | "USAID will not be moving forward with this award" | ruling, p. 5 |
| November 2023 | Vistant's owner hands over control of the company | Justice agreement, p. 4 |
| January 18, 2024 | The joint venture sues | docket of case 24-79 |
| January 30, 2024 | USAID lifts Vistant's suspension | ruling, p. 6 |
| June 12, 2024 | A judge voids USAID's no and orders a new look (public since June 24) | ruling, p. 21 |
| August 16, 2024 | USAID signs the contract with the joint venture | USAspending.gov |
| February 26, 2025 | USAID ends that contract | USAspending.gov |
| June 12, 2025 | Vistant admits the conspiracy, 581 days after the notice was published | Justice release and agreement |

## The $800 million contract
The joint venture, PMCG CollaborateUp JV LLC, belonged to CollaborateUp (51%) and Vistant (49%). Its contract had a ceiling of $800,000,000. USAID committed $10,000 and spent $0. 18 firms had a contract of that name. CollaborateUp is accused of nothing.

## What speaks against it
- **The owner was out before the suspension was lifted.** Vistant also entered into an Administrative Agreement with USAID over this matter. The Justice agreement (pp. 4-5) says both. It credits the company for the change of control and a stronger compliance program, and prints no date for the agreement with USAID.
- **The suspension was preliminary.** USAID lifted it itself. The ruling and the Justice agreement don't say why.
- **The money was competed for.** The four large contracts are recorded as competed set-asides with 3 to 5 offers, the regional agreement behind the orders with 10.
- **Other agencies bought from Vistant after the confession, too.** From June 13, 2025 to December 2026 the net sum of all agencies is $2,352,076.06. The Defense Health Agency added $1,636,341.62. An order paid for by the State Department, signed on September 25, 2025, stands at $933,969.47.

The rest is in [LIMITS.md](LIMITS.md).

## Told before
The Daily Wire reported on June 17, 2025 on the suspension and the joint venture, and that contracts went on to Vistant afterwards. This page adds the sum and its two parts.

## Sources
- U.S. Court of Federal Claims, PMCG CollaborateUp JV LLC v. United States, No. 24-79, June 24, 2024: https://ecf.cofc.uscourts.gov/cgi-bin/show_public_doc?2024cv0079-35-0
- U.S. Department of Justice, release of June 12, 2025, reprinted by USAID's inspector general: https://oig.usaid.gov/node/7746
- Deferred Prosecution Agreement, United States v. PM Consulting Group LLC, D. Md. 8:25-cr-00173, June 12, 2025: https://www.gibsondunn.com/wp-content/uploads/2026/01/Vistant-DPA.pdf
- USAspending.gov, the contract files of 2018 to 2025 and the live service: https://www.usaspending.gov
- The Daily Wire, June 17, 2025: https://www.dailywire.com/news/usaid-800m-migration-feds-bribes

`sources.tsv` has the day each one was opened and its checksum.

## How to check
`python3 build/count.py --check` adds up the money from `sources/` again, compares it with a second count from the live service of USAspending.gov, and stops on any changed number. `python3 build/count.py` writes the tables. `python3 build/draw.py` draws the cards (needs Pillow). On USAspending.gov, search for PM Consulting Group LLC and the awarding agency USAID: the live service shows $29,654,278.15 for the same days, because three orders of late 2024 ($723,973.47) now stand under the State Department.

# America paid $23 million for clean water. Every sample was unsafe.

![The card: on top the fact sheet of USAID with "reliable, clean drinking water directly to the homes" marked. Left, the results of two laboratories for seven houses and three water tanks: UNSAFE in all 19 results, one field without enough water to test. Right, the report's words on the samples and its photo of a donkey pulling a cart of blue water jugs. Below: 1 of 4 engineers, 0 of 2 electricians, 1 percent of the costs covered by water bills, 33 percent planned.](CARD.png)

**A second card, one point only:**

![America paid $23 million for clean water. Every sample was unsafe.](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

USAID built a water system for Jacobabad, Pakistan, at a cost to the U.S. government of $23 million. USAID's inspector general, its independent watchdog, had the water tested in November 2024. **All 19 results of the two laboratories say "Unsafe for drinking"** ([audit](https://oig.usaid.gov/sites/default/files/2025-03/Final%20Audit%20Report-Construction%20Sustainability%20USAIDPakistan%20Did%20Not%20Ensure%20That%20Recipients%20Could%20Use%20Operate%20and%20Maintain%20the%20Selected%20Water%20Supply%20System%20and%20Schools%20as%20Intended.pdf), March 4, 2025, pages 19 and 20 as printed).

## The promise

> "USAID partnered with the local government to construct a new system to provide reliable, clean drinking water directly to the homes of 300,000 residents of Jacobabad for the first time in decades."

> "The same program is now building a new wastewater system for the city and has trained a team of municipal technicians and managers to operate and maintain these services."

Both sentences follow each other in USAID's [Pakistan infrastructure fact sheet](https://web.archive.org/web/20250116224006/https://www.usaid.gov/sites/default/files/2024-05/2023-%20USAID_%20Infrastructure%20Fact%20Sheet.pdf). The Internet Archive saved the same file from USAID's website four times:

| Saved, UTC | |
| --- | --- |
| 2024-09-27 15:06 | [copy](https://web.archive.org/web/20240927150608/https://www.usaid.gov/sites/default/files/2024-05/2023-%20USAID_%20Infrastructure%20Fact%20Sheet.pdf) |
| 2024-12-06 02:44 | [copy](https://web.archive.org/web/20241206024407/https://www.usaid.gov/sites/default/files/2024-05/2023-%20USAID_%20Infrastructure%20Fact%20Sheet.pdf) |
| 2025-01-16 22:40 | [copy](https://web.archive.org/web/20250116224006/https://www.usaid.gov/sites/default/files/2024-05/2023-%20USAID_%20Infrastructure%20Fact%20Sheet.pdf) |
| 2025-02-01 02:25 | [copy](https://web.archive.org/web/20250201022555/https://www.usaid.gov/sites/default/files/2024-05/2023-%20USAID_%20Infrastructure%20Fact%20Sheet.pdf) |

Three of the four copies are from after the tests. The first three were downloaded and are the same byte for byte, and the Archive's fingerprint is the same for all four. By its own data the file was made on April 22, 2024. Its name begins with "2023", so the words may be older than the file. The sheet could be opened at its address, but USAID's own [list of Pakistan fact sheets](https://web.archive.org/web/20241213081411/https://www.usaid.gov/pakistan/fact-sheets), saved on December 13, 2024, doesn't link it. The sentence says what the system was built to provide. It isn't a statement on the water that came out.

## The tests

| Place | Laboratory | Chlorine | Total coliform | E. coli | Conclusion |
| --- | ---: | --- | --- | --- | --- |
| House 1, Neighborhood A | 1 | N/A | N/A | N/A | N/A |
| House 2, Neighborhood A | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 3, Neighborhood B | 1 | Unacceptable level | Unacceptable level | Acceptable level | Unsafe for drinking |
| House 4, Neighborhood B | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 5, Neighborhood B | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 6, Neighborhood C | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 7, Neighborhood C | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| Water Tank, Zone A | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| Water Tank, Zone B | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| Water Tank, Zone C | 1 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 1, Neighborhood A | 2 | Unacceptable level | Unacceptable level | Acceptable level | Unsafe for drinking |
| House 2, Neighborhood A | 2 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 3, Neighborhood B | 2 | Unacceptable level | Unacceptable level | Acceptable level | Unsafe for drinking |
| House 4, Neighborhood B | 2 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 5, Neighborhood B | 2 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| House 6, Neighborhood C | 2 | Unacceptable level | Unacceptable level | Acceptable level | Unsafe for drinking |
| House 7, Neighborhood C | 2 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| Water Tank, Zone A | 2 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| Water Tank, Zone B | 2 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |
| Water Tank, Zone C | 2 | Unacceptable level | Unacceptable level | Unacceptable level | Unsafe for drinking |

19 of 19 results are unsafe, 19 of 19 have too many coliform bacteria, and 15 of 19 have too much E. coli. One sample is missing: "Lab 1 could not collect sufficient water from House 1-Neighborhood A for testing as the home’s water supply was limited." The report's text counts 18: "All 18 water samples that the independent laboratories tested had unacceptable levels of E-coli or coliform, and the residual chlorine level was almost nonexistent." The report doesn't explain the difference. For E. coli and for coliform bacteria its limit is 0 in 100 milliliters. It prints no counts, only "acceptable" or "unacceptable", so this page can't say how much was found.

## What the inspectors saw

- Water came "once or twice a week with no fixed timing and long periods without water".
- "We noted anecdotal accounts from residents of “odiferous” and “discolored” water that caused illness when consumed and rashes when used for bathing."
- "Uncovered openings in a structure built to protect valves left the valves submerged in rainwater and exposed to elements including animal droppings."
- Under the photo of the cart: "Despite USAID’s intervention, Jacobabad residents continued to rely on private vendors like this one for clean water."

## Why it kept going wrong

USAID's plan was for at least 4 engineers and 2 electricians: "the staff for the water supply system included only one of the four necessary engineers and no electricians". On the bills: "utility revenues covering only 1 percent of expenses, compared to the 33 percent that USAID/Pakistan had anticipated". By the word of city officials "the water supply system employed less than half of the necessary personnel due to low government salaries". The whole budget for running the system was short by nearly 17 percent (audit, page 10), so other money covered most of what the bills did not.

City officials gave a reason why the water didn't run at full power: "a 2-year delay in the completion of the wastewater facility prevented the recipient from running the water supply system at full capacity to avoid overwhelming the existing drainage capacity". The wastewater system was USAID's own part of the job. In 2021 "the mission completed and handed over the water supply system to the Municipal Committee and extended the wastewater disposal system completion date to 2025".

After its check of 2017, "the mission did not reassess the Municipal Committee’s capability to fund operations and maintenance", though "Between 2017 and 2021, Pakistani currency declined in value by more than 50 percent, and inflation more than doubled." "USAID/Pakistan took preliminary measures after the 2021 handover to address financial and human resource challenges. In 2022, the mission implemented a separate activity" to help the city. The final reports of two such projects raised "concerns with the lack of technical staff and the recipient’s inability to generate revenue". "Despite these reports, the mission did not adjust its response to ensure that the recipients effectively addressed the challenges."

"In March 2024, USAID/Pakistan officials met with officials from the government of Sindh to discuss outsourcing MSP-S systems management to ensure long-term sustainability. However, the meeting did not result in an action plan" to address the challenges.

## What speaks against a big reading

1. **Residents praised the water.** A resident told AFP in February 2025: "The dirty water we used to buy was harmful to our health and falling ill would cost us even more". And then: "This water is clean. The supply cannot be stopped." The first sentence is on the water bought from sellers, the second on USAID's. Another resident: "This has transformed our lives." AFP writes: "Residents complain the Jacobabad supply is patchy but still describe it as an invaluable service in a city where the alternative is buying water from private donkey-drawn tankers." ([AFP in The Jakarta Post](https://web.archive.org/web/20250222130844/https://www.thejakartapost.com/world/2025/02/22/trump-aid-cut-imperils-water-scheme-in-scorching-pakistan-city.html))
2. **It is one round of tests**, at seven houses and three tanks, in one month. It doesn't show what the water was like in other years.
3. **The city was responsible for the system.** "In April 2021, USAID/Pakistan completed the water supply system and transferred ownership to the Municipal Committee, which became responsible for the system’s operation and maintenance."
4. **USAID says it is too early to judge.** "MSP-S is not a completed program; therefore, it is premature to judge final use, operation, and maintenance of the infrastructure." Once the wastewater part was finished, it wrote, "drinking water will be supplied to households on a continuous basis thus addressing one of the principal factors negatively affecting water quality (extended periods of stagnant water)". USAID also denies that it stopped checking the risks. It says that it assessed them throughout and gave more technical help (audit, pages 21, 22 and 25).
5. **The project was suspended by the aid freeze.** "MSP-S was suspended pursuant to the U.S. President’s Executive Order No. 14169 on Reevaluating and Realigning United States Foreign Aid dated January 20, 2025". The tests are from before that day. AFP reported what followed at HANDS, the nonprofit that worked on the system: "Forty-seven staff, including experts who manage the water purification and service the infrastructure, have been sent home." Its head said: "Since everything is just suspended we have to withdraw our staff and we have to withdraw all services for this water project".
6. **No paper here says that the people in charge of the fact sheet knew the results.** The inspectors write: "We provided our draft report to USAID/Pakistan on January 31, 2025."
7. **Shocks.** In the flood of 2022 the district was "the worst affected district in Sindh Province with more than 60 percent of the entire district covered in water", USAID wrote. It names the COVID pandemic, too.
8. **The accounts of illness are called anecdotal** by the inspectors themselves.
9. **The water from private sellers can be bad, too.** AFP reports, from HANDS, that the private tankers "often contain contaminants like arsenic".
10. **The inspectors blame no builder** and name no fraud. They blame upkeep, money, staff and USAID's follow-up.

The American ambassador had come for the opening ceremony in February 2014. "According to him, the project will be completed by 2015." ([The Express Tribune](https://web.archive.org/web/20140303000429/http://tribune.com.pk/story/673581/a-helping-hand-usaid-provides-36m-for-water-filtration-project))

## The tables

- [Every water test](tables/the_water_tests.tsv)
- [Who runs it](tables/who_runs_it.tsv)
- [The fact sheet online](tables/the_fact_sheet_online.tsv)
- [The sentences](tables/the_sentences.tsv)

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers, `--papers FOLDER` finds every quotation in its paper and reads the test results out of the report again. [Addresses and file hashes](sources.tsv). Page numbers are the printed ones. The yellow on the card is added. The photo is by the inspector general's office, September 2024, turned upright and cropped, and the seller isn't shown.

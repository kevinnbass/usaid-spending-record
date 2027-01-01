# Kissinger asked Ford to slow births in poor countries: 13 came first

**In October 1975 Henry Kissinger asked President Ford to approve a plan to slow births in poor countries, and Ford approved it. 13 countries came first. In 1974, 1975 and 1976 the documents on it also dealt with how it would look to those countries. In 1976 India, one of the 13, was weighing forced sterilization, and the yearly report to Ford advised American officials not to comment on that in public.**

![Two passages from the State Department's pages, a letter of December 1974 and Kissinger in April 1976, with the words on how it looks marked](CARD.png)

| Day | Who | What the document says |
|---|---|---|
| April 24, 1974 | Kissinger, order for the study, for President Nixon | "a study of the impact of world population growth on U.S. security and overseas interests". It names no country. |
| May 31, 1974 | The head of USAID, at lunch with Kissinger and outside experts | "food aid be accompanied by conditions in the population field" |
| May 31, 1974 | Philip Handler, outside guest, answers him | "How do you do that internationally without appearing racist?" |
| December 14, 1974 | Robert Ingersoll's letter to Ford with the study | "in such a way as to minimize criticism that they are directed against the interests of the developing countries" |
| October 16, 1975 | Kissinger's memorandum to Ford, approved by Ford | the same advice, "minimize criticism" |
| November 26, 1975 | The decision | "his or her right to choose freely family goals and family planning alternatives" |
| April 10, 1976 | Kissinger in his office | "we cannot look just as if we are trying to hold others down" |
| 1976, sent July 29 | First yearly report, from a committee under Kissinger's deputy | "lest population programs otherwise be seen as primarily serving U.S. interests rather than those of other countries" |
| The same | On India | "We recommend that U.S. officials refrain from public comment on forced-paced measures" |
| June 3, 1977 | Cable of the Carter administration | "has been reapproved at the highest levels of the new administration" |

## The plan in numbers

![13 countries with 47 percent of the world's population growth, by name](CARD_2.png)

- **13 countries, 47 percent of the world's population growth:** India, Bangladesh, Pakistan, Nigeria, Mexico, Indonesia, Brazil, the Philippines, Thailand, Egypt, Turkey, Ethiopia and Colombia.
- **The goal:** an average of two children a family, all over the world, by the year 2000. For all developing countries together that meant 3 billion fewer people in 2050 than the UN's medium forecast. The world forecast was over 11 billion. The 3 billion is not a number for the 13.

## India

| Year | Target of India's government | Sterilizations |
|---|---|---|
| 1975-76 | 2,485,000 | 2,624,755 |
| 1976-77 | 4,255,500 | 8,132,209 |

This was India's own program with India's own targets. The count holds free and forced sterilizations together. In 1976 India did not want direct American help with population. All 31 rows are in `tables/3_india_sterilizations_by_state.tsv`.

## What speaks against it

- **The decision asks for free choice.** So do the order for the study and the cable of 1977.
- **The letter to Ford asks for more food aid and names no condition.** The condition was proposed at a lunch, seven months before.
- **The sentence after "minimize criticism"** draws a conclusion for the poor: for that reason the plan stresses the well-being and the economic progress of the poorest countries.
- **The sentence after the advice on India** calls India's demand understandable and names "moral considerations as well as practical obstacles to involuntary sterilization programs".
- More in `LIMITS.md`.

## Where it comes from

The State Department prints these documents in Foreign Relations of the United States, 1969-1976, Volume E-14, Part 1, and 1977-1980, Volume II. India's numbers are from its Home Ministry's answer to Parliament of August 19, 2025, which takes them from the Shah Commission. `sources.tsv` has each address, the day it was opened and its checksum. The study has been public and discussed for decades.

`tables/1_what_the_documents_say.tsv` has each quoted line with its day, speaker, place and address. `tables/2_the_13_countries.tsv` has the names.

## How to check

`python3 build/count.py --check` adds India's 31 rows again in all four columns, counts the 13 names and holds the quotations of this page against table 1. It stops on any change. With `--papers DIR` it also looks for each quotation in the saved web pages (`d113.html`, `d114.html` and so on, named after the end of the address). `python3 build/draw.py` draws the cards and needs Pillow.

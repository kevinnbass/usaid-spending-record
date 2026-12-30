# USAID offices on their "communication nightmares": they came from Americans

![A sentence cut out of page 14 of a USAID report on disinformation, with two passages marked: communication nightmares actually came from certain corridors of the US, and US politics as part of the problem. Under it, how many offices said what: all, 67 percent, most, some, one person. Then a struck-out line from page 1, internal to USAID staff only and is not to be circulated, and a footnote: USAID doesn't have a formal, approved lexicon of terms.](CARD.png)

USAID asked its offices abroad about disinformation. Some of them said that their "communication nightmares" came from the US and were tied to "special interest groups and certain think tanks". The report asks how to deal with "US politics as part of the problem".

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

The report is ["Findings – Information Resilience: USAID Mission Consultations Read Out"](https://www.usaid.gov/files/MDM%20report_%20read%20out.pdf), 21 pages, 2023. USAID was the American agency for foreign aid, and a mission is one of its offices in another country. An [earlier version](https://www.usaid.gov/files/BACK%20UP%20MDM%20report_%20read%20out.docx%20%28converted%29.pdf) is dated May 2023 and has the same sentence on page 12.

## The sentence, page 14

> Some Missions reported that their communication nightmares actually came from certain corridors of the US and were tied to special interest groups and certain think tanks – this raises the question of how to incorporate and deal with US politics as part of the problem.

You find it under "Challenges", in the section "On Communication".

## How many offices said what

The report rests on interviews with staff of 21 missions between October 2022 and February 2023 (page 2).

| How many | Words of the report | Page |
| --- | --- | ---: |
| all | "Coordination and collaboration with tech companies and social media platforms was of interest to all USAID Missions" | 17 |
| 67% | "67% Missions viewed as a significant concern" | 4 |
| 33% | "33% Missions viewed as a general concern" | 4 |
| most | "most Missions prefer to not respond as the best course of action" | 13 |
| some | "Some Missions reported that their communication nightmares actually came from certain corridors of the US and were tied to special interest groups and certain think tanks – this raises the question of how to incorporate and deal with US politics as part of the problem." | 14 |
| one person | "One interviewee noted that USAID needs to have better links to American tech platforms" | 17 |

[Every quotation, with document, page, address and day](tables/quotations.tsv).

## What was counted

We counted these letters in all 21 pages of the report. Capital letters don't count, and letters inside a longer word do ("American" is also in "Americans").

| Letters | Times | Pages |
| --- | ---: | --- |
| nightmare | 1 | 14 |
| think tank | 1 | 14 |
| special interest | 1 | 14 |
| US politics | 1 | 14 |
| American | 1 | 17 |
| Kremlin | 9 | 4, 5, 6, 7 |
| Russia | 12 | 5, 7, 10, 12 |
| PRC | 3 | 4, 5 |
| China | 1 | 4 |
| disinformation | 84 | 19 of 21 pages |
| wait and see | 3 | 13, 14 |
| right wing | 1 | 5 |
| conservative | 0 | none |
| Republican | 0 | none |
| zebra crossing | 0 | none |

The one "right wing" is on page 5, about messages from the Kremlin's side, and not about the American groups. "Zebra crossing" is there to show that a zero is a real zero. [The table](tables/words_counted.tsv).

## What speaks against a big reading

1. **It's one sentence, and only some offices said it.** The report gives no number and names no office. Our headline says "offices", and the report says "Some Missions".
2. **The report prefers to wait and see.** Page 13: "the best strategy is to monitor, wait and see, and be ready to act if needed, but it’s often the case that the reacting to disinformation in a public or pronounced way makes the problem worse than it would otherwise be." Most missions preferred not to respond.
3. **It doesn't name anybody.** Not the groups, not the think tanks, and not what they had said. It speaks of "corridors of the US", and "Americans" is our word for that.
4. **"The problem" can be read more mildly.** The sentence is about trouble with communication, and it "raises the question" of US politics. It doesn't call the groups' words disinformation. That it's in a report on disinformation is a fact, and what follows from it is a reading.
5. **The report's main subject is elsewhere.** It speaks of the Kremlin or Russia 21 times and of US politics once. What alarmed the missions more, page 4: "Missions did not flag foreign malign influence as their number one concern, as they were more alarmed by state-sponsored disinformation and everyday acts of mis- and disinformation as perpetrated by citizens, influencers, and everyday people."
6. **There was a list of some terms.** The whole footnote on page 4: "It is noteworthy that USAID doesn't have a formal/ approved lexicon of terms. There are, however, some terms in the USAID Disinformation Primer, but these are not necessarily used or adopted by all."
7. **The line on page 1 is struck out.** "Internal to USAID staff only and is not to be circulated" is printed there, and in the published copy a red line runs through it, as through "Sensitive But Unclassified" on the pages. The document doesn't say who drew it or when. Such a line on an internal report is nothing unusual.
8. **An interest in tech companies isn't a request to delete something.** Page 17 speaks of working with them on programs and of talks about "content and platform regulation". It shows no request about an American.
9. **Part of it was told before.** A [writer on Substack](https://digitalgunny.substack.com/p/usaids-information-resilience-council) quoted the words on the "communication nightmares" on Dec. 4, 2026.

## Check it

Open [the report](https://www.usaid.gov/files/MDM%20report_%20read%20out.pdf) at page 14.

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With both PDFs in a folder, saved under their names in [the list of sources](sources.tsv), `--papers FOLDER` finds every quotation on its page and counts the letters again. That needs `pdftotext`. The cuttings on the card are prints of pages 1, 4 and 14, and the marks under the words are ours.

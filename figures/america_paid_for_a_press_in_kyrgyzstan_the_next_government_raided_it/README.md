# America paid for a printing press in Kyrgyzstan, and the next government raided it

**The State Department paid for a printing press in Kyrgyzstan that opened in November 2003. John McCain chaired the foundation that ran it when it opened. It printed the newspapers of President Askar Akayev's opponents. When its power was cut five days before an election in February 2005, the American embassy sent two generators. Akayev fled a month later. On April 20, 2007, security officers of the next president's government raided the same press and took the print runs of four opposition newspapers.**

The payer was the State Department, not USAID. Norway's foreign ministry and the Open Society Institute gave additional support.

![The State Department's sentence on the raid of April 20, 2007: act of censorship by a government that has benefited from a free press](CARD.png)

| Day | What happened | Source |
|---|---|---|
| November 14, 2003 | The press opens. The project cost about $1 million | Freedom House, Radio Free Europe/Radio Liberty |
| February 17, 2005 | Akayev on state media: the newspaper MSN's position is "akin to systematic information terror" | OSCE election observers |
| February 22, 2005 | The electricity at the press is cut, with "an involvement of the state Severelektro company" | OSCE election observers |
| February 23, 2005 | The American embassy sends two generators | New York Times |
| February 27, 2005 | First round of the election | OSCE election observers |
| March 8, 2005 | The electricity is fully back | OSCE election observers, New York Times |
| March 24, 2005 | Akayev flees | Committee to Protect Journalists |
| October 5, 2005 | MSN's political editor presents credentials as the new government's envoy in Vienna | United Nations |
| April 20, 2007 | Some 30 security officers raid the press and take the print runs of four newspapers. The prime minister later apologized | Committee to Protect Journalists, Freedom House |
| April 2010 | President Kurmanbek Bakiyev is deposed and flees the capital | Committee to Protect Journalists |

![The two presidents and the press on one time line, 2003 to 2010, with the power cut and the raid](CARD_2.png)

## The money around it
From fiscal 1992 to 2004 Washington budgeted $749.0 million in aid for Kyrgyzstan, 14.6 percent of it for democracy programs. That is $109.35 million, or about one dollar in seven. The yearly table of a later report, thirteen years added, gives $109.26 million. These sums are budgeted, not paid, and the press is not added to them.

## Tables
- `tables/1_the_press_day_by_day.tsv`: each day with the exact words of its source.
- `tables/2_numbers_of_the_post.tsv`: every number, the democracy money in two ways.
- `tables/3_every_sentence_and_its_source.tsv`: 42 short quotations with their addresses.

`sources.tsv` has the address, the day of the copy and the checksum of each source. `sources/` has the quotations and the yearly aid table.

## How to check
`python3 build/count.py --check` makes the tables again and stops on any changed number or day. `python3 build/count.py` writes them. `python3 build/draw.py` draws the cards (needs Pillow).

## What speaks against it
- Editors chose the stories. The American in charge of the press: "I print papers; I don't edit them."
- Washington said that it "did not 'mastermind' the coup". People protested against a fraudulent election and corruption.
- The authorities denied a political reason for the power cut and put the responsibility on the printing house.
- Akayev's own foreign minister and the head of security in his office sat on the foundation's board.
- The prime minister apologized for the raid, and in 2007 the press was the country's leading newspaper printer.

More in `LIMITS.md`. The New York Times told the story of the press, the photos and the generators on March 30, 2005.

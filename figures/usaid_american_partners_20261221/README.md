# USAID's money by the home of the partner

USAID committed $483.17 billion in fiscal years 2001 to 2025. $230.40 billion of it, 47.7%, was committed to partners that the government's file lists as American: companies, charities, church groups, universities and the government's own offices. Partners listed as foreign, every government, charity, company, church group and university together, have $68.95 billion, 14.3%.

| Part | Committed | Share |
| --- | ---: | ---: |
| American partners | $230.40 billion | 47.7% |
| · companies | $93.67 billion | 19.4% |
| · charities | $67.30 billion | 13.9% |
| · the U.S. government's own offices | $42.78 billion | 8.9% |
| · universities and research institutes | $13.37 billion | 2.8% |
| · church groups | $13.28 billion | 2.7% |
| UN bodies, the World Bank and other multilateral bodies | $132.32 billion | 27.4% |
| Foreign partners | $68.95 billion | 14.3% |
| International charities, partnerships and networks | $51.50 billion | 10.7% |

Without the U.S. government's own offices the American part is $187.62 billion, 38.8% of the whole.

`tables/parts.tsv` has every sub-category with its sum, `tables/largest.tsv` the 15 largest named partners of each part. Both are made by `build/count.py` from `../usaid_largest_partners/record/partners_all.tsv`, all 3,629 partner ids of the file:

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the government's own file, follow step 2 of `../usaid_largest_partners/REPRODUCE.md`.

## What this does not show

Where the money was spent. A partner's label says where its home is, not where it worked, and an American charity can spend a grant abroad. The amounts are commitments, not payments. The rest is in [LIMITS.md](LIMITS.md).

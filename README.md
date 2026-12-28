# Poora Daam

**Was the farmer paid in full?** A [BharatGen Playground](https://playground.bharatgen.com/vision/studio/build) workflow for Track 1, Paperwork on autopilot (Patram Innovision Hackathon).

Patram 1.5 reads three mandi papers: the weighbridge slip, the sale bill and the payment advice. Code works the money out again, starting at the scale. There are only three answers:

| Answer | Meaning |
|---|---|
| PAID IN FULL | Nobody needs to look. |
| ASK FOR THE MONEY | The papers belong together and money is missing. Shows the exact rupees. A helper confirms before the farmer asks. |
| A PERSON DECIDES | A paper is blurred, missing, wrong or from another sale, or there may be a fair reason. No accusation, no all clear. |

[Try the recorded cases](https://poora-daam-was-the-farmer-paid-in-full-recorded-yjuws2fgv2.openbot.site) · [Video](https://youtu.be/XIbzaaFA3Qo) · [Two-page write-up](docs/write-up.pdf) · [Results table](results/results.csv)

## Why this is hard

In case A14 the slip subtracts wrong by 200 kg, and the bill and the payment copy the wrong figure. All three papers match. The farmer is still Rs 4,882 short. A tool that asks "do the papers match?" says yes. This one starts at the scale and says no.

## Results

| Cases | How many | Answer as written down first |
|---|---|---|
| Clean, paid in full | 10 | 9 of 10 |
| Money missing | 10 | 9 of 10 |
| A person must decide | 10 | 10 of 10 |
| **Total** | 30 | **28 of 30** (24 of 24 main, 4 of 6 in the fresh layout) |

It never said "paid in full" when money was missing, and never asked for money that was not missing. It asked in 9 cases, and the rupees were exact to the paisa in all 9.

**The two misses, F26 and F28, are both crooked photos of the new Form J.** The label and its number are far apart on that form, and Patram read the numbers one row off (the price as the weight, and so on). The weight came back empty and the bill price made no sense, so the checks sent both to a person. F26 was a clean case, so that is one needless review. F28 had Rs 3,488.80 missing, and a person would have to find it. I left the workflow as it was and report the misses, because fixing it on these cases would make them no longer fresh. A straight photo is the safer advice today.

**Why starting at the scale matters.** On the same readings, a check that only asks "do the papers match, and does the bill add up?" passes 5 of the 10 cases with money missing (A10, A12, A14, A15, F27). In those, every paper agrees with the others and the farmer is still short.

Every row, with the reason, is in [results.csv](results/results.csv). The comparison is in [match-only.csv](results/match-only.csv).

## Run it again

1. Open [Build your own workflow](https://playground.bharatgen.com/vision/studio/build) and import `workflow/poora-daam-batch.json` (many farmers) or `workflow/poora-daam.json` (one farmer).
2. **One farmer:** put the three files of any folder in `documents/` on the three document steps, in order, and press Run.
3. **Many farmers:** add the files to each document step in the same case order (all the `1-slip.jpg`, then all the `2-bill.jpg`, then all the `3-payment.jpg`).
4. **Run at most 4 cases a minute.** The Playground takes about 15 uploads a minute. After that it says "Patram 1.5 is busy". Those rows are not charged. Run them again.
5. Compare with `expected.csv` and `expected_fresh.csv`. A case costs 20 credits.

To score a downloaded batch result: `python score.py` reads `results/final-run-raw.json`, which is the Playground's own JSON.

**Your own papers:** any clear photo works if it shows the fields listed in the three "From the ..." steps. The rates are for paddy, season 2026-27. For another crop or state, change the support price and the list of charges in the "Full price checks" step.

## What is in here

| Path | What |
|---|---|
| `workflow/` | The two workflow files, and the one-question try |
| `documents/`, `expected.csv` | 24 synthetic cases and the outcome written down for each |
| `documents_fresh/`, `expected_fresh.csv` | 6 more cases in a different layout |
| `results/` | Raw Playground output and the tables made from it |
| `make_*.py`, `score*.py` | Scripts that made the papers, the workflow, the page and the scores |

## Honest notes

- **One misread in testing.** In the first batch, clean case C04 (a crooked photo) went to a person, because Patram read the bank account as the bill number. I made two hints clearer and ran everything again. So the 24 main cases helped shape the workflow. The six fresh ones did not, and they scored lower.
- **One harmless misread.** In A16, Patram read the market fee as 289.09, not 1,289.09. The answer was still exact, because a fee the farmer should not pay is left out of the sum anyway.
- **Patram reads, it does not judge.** I also asked it for the verdict directly, in one Extract step, on nine cases. It returned empty answers, so I stopped and do not count that as a fair comparison.
- **Busy errors.** The Playground takes about 15 uploads a minute. Rows that failed with "busy" were run again. They are kept in the raw results.
- **Synthetic papers.** Every name, account, firm and paper is invented. I made both the papers and the rules, so real mandi papers will be harder. No real papers were tested.
- **Rules are settings, not legal advice.** The support price (Rs 2,441 Common, Rs 2,461 Grade A) is from the [government release](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260617). That the buyer bears commission follows the [Haryana market rules](https://indiankanoon.org/doc/8983110/), rule 2(11), and the [Punjab Act of 1961](https://prsindia.org/files/bills_acts/acts_states/punjab/1961/1961PB23.pdf). The 17% moisture limit comes from earlier seasons and was not confirmed for 2026-27, so it only sends a case to a person.
- **It trusts the gross and empty weights on the slip.** A scale that is itself wrong cannot be caught from paper.
- **AI help.** Built with an AI assistant (OpenBot), which wrote the scripts, workflow and text and ran the tests in the Playground.

MIT licence.

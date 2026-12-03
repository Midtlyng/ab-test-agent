# Hillstrom e-mail test: results in plain words

Made by `src/09_analysis_hillstrom.py` (analyst run 1). Every number below is rounded from a file in `results/`.
These results have not yet been through the independent checks. The verdict comes later, from the checks, not from this text.

## The question

"Do the men's or women's emails make people buy more, and does it work differently for new customers?"

## What was tested

Customers were split at random into three groups: a men's e-mail, a women's e-mail, and no e-mail.
Because the split was random, comparing the groups estimates the effect of being sent each e-mail.
All 64000 customers are used. No one was removed and no value was changed or capped.
Each group was followed for two weeks after the e-mail.

The main measure (the primary outcome) is **conversion**: did the customer buy anything in those two weeks.
Visits to the website and dollars spent are also shown. They are secondary: they support the answer but are not the answer.

## Terms used once

- **Percentage point**: the plain gap between two percentages, found by subtracting one from the other.
- **Relative change**: the gap as a share of the no-e-mail level. If the e-mail group's share is double the no-e-mail share, the relative change is one hundred percent.
- **95% interval**: the range of effects the data are consistent with. Values outside it fit the data poorly.
- **p-value**: how often a gap this large would show up by chance if the e-mail had no effect at all. Small means chance alone is an unlikely explanation. We use 0.05 as the line.

## Answer: did the e-mails make people buy more?

Source: `results/analysis.json` (same numbers in `results/effects.csv`).

- **Mens E-Mail**: 1.25% bought, against 0.57% with no e-mail. Estimated effect: 0.68 percentage points higher (95% interval 0.50 to 0.86 percentage points, p < 0.001). Relative change: 119%.
- **Womens E-Mail**: 0.88% bought, against 0.57% with no e-mail. Estimated effect: 0.31 percentage points higher (95% interval 0.15 to 0.47 percentage points, p < 0.001). Relative change: 54%.

The data are consistent with both e-mails raising the share of customers who bought, over these two weeks.
For both, the 95% interval lies above zero. The men's e-mail is the headline comparison. This was a choice, explained in `choices.md`. Both are reported in full.

The relative changes look large because few customers buy at all in two weeks. A small gap in percentage points becomes a large relative change.

## Secondary measures (no correction for running several tests)

Source: `results/analysis.json` (same numbers in `results/effects.csv`).

Website visits:
- Mens E-Mail: 18.3% visited, against 10.6%. Estimated effect 7.7 percentage points higher (95% interval 7.0 to 8.3 percentage points, p < 0.001).
- Womens E-Mail: 15.1% visited, against 10.6%. Estimated effect 4.5 percentage points higher (95% interval 3.9 to 5.2 percentage points, p < 0.001).

Spend per customer (everyone counted, including those who spent nothing):
- Mens E-Mail: $1.42 per customer, against $0.65. Estimated effect $0.77 higher (95% interval $0.49 to $1.05, p < 0.001).
- Womens E-Mail: $1.08 per customer, against $0.65. Estimated effect $0.42 higher (95% interval $0.17 to $0.68, p = 0.001).

These were tested alongside the main measure with no correction for the number of tests. Treat them as support, not as separate findings.

## Does it work differently for new customers?

Source: `results/analysis.json` (subgroup block) and `results/subgroup_newbie.csv`.

"New" means the customer first bought within the year before the test. The analysis split all customers into existing (31856) and new (32144) and repeated the main comparison in each part.

Existing customers:
  - Mens E-Mail: 1.39% against 0.77%. Estimated effect 0.62 percentage points (95% interval 0.34 to 0.90 percentage points, p < 0.001).
  - Womens E-Mail: 0.87% against 0.77%. Estimated effect 0.09 percentage points (95% interval -0.15 to 0.34 percentage points, p = 0.45).

New customers:
  - Mens E-Mail: 1.11% against 0.37%. Estimated effect 0.74 percentage points (95% interval 0.51 to 0.97 percentage points, p < 0.001).
  - Womens E-Mail: 0.90% against 0.37%. Estimated effect 0.53 percentage points (95% interval 0.31 to 0.74 percentage points, p < 0.001).

Two separate intervals do not show a difference by themselves. One interval can include zero and the other not, even when the two effects are close. To ask the question directly, I also compared the two effects. This comparison is descriptive: the plan did not fix it in advance, and there is no correction for multiple tests.

- Mens E-Mail: the estimated effect for new customers minus the estimated effect for existing customers is 0.12 percentage points (95% interval -0.24 to 0.48 percentage points, p = 0.52).
- Womens E-Mail: the estimated effect for new customers minus the estimated effect for existing customers is 0.43 percentage points (95% interval 0.11 to 0.76 percentage points, p = 0.008).

For the men's e-mail, the data are consistent with the same effect for new and existing customers.
For the women's e-mail, the data are consistent with a larger effect for new customers than for existing ones. For existing customers the interval includes zero.
I am not sure this difference is real. It is one extra test, chosen after the main plan, and it should be confirmed in a new test before anyone acts on it.

## Were the groups alike before the e-mail?

Source: `results/balance.csv`.
The three groups were compared on five things known before the e-mail: months since the last purchase, last year's spend, men's purchases, women's purchases, and new-customer status.
All standardised differences (gap in averages divided by the typical spread) are between -0.009 and 0.008. The groups look alike on these measures. The formal balance test is part of the independent checks.

## What this cannot tell you

- Whether the e-mails are worth sending. There is no cost data, so nothing here is about profit.
- What happens after two weeks. The effect could fade or last; this test does not show it.
- Whether the same holds for other customers, other shops or other times. This is one test in one shop.
- Why the e-mails worked. The data show the size of the gap, not the reason.

## Limits

- One dataset, one two-week window.
- The visit and spend results and the new-customer comparison are not corrected for running several tests.
- The difference between new and existing customers was not fixed in the plan. It is descriptive.
- The headline arm was chosen after the results were seen (see `choices.md`).

## A next step

If you plan to send one of these e-mails again, run a new test that names its main question in advance. Include costs, so the result can speak to profit. If the new-customer pattern matters to you, make it the main question of that test.

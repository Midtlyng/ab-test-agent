<!-- Orchestrator header, added 3 Dec 2026. Not written by the expectation sub-agent. -->
> **Provenance.** The orchestrator (main session) wrote this file. Everything below the line is the
> expectation sub-agent's draft, copied word for word from its denied Write call in
> `docs/expectation_run/stream.jsonl` (`permission_denials`). The Write was denied by a wrong
> permission rule (M31), not by the gate hook. Run made by `src/08_expectation_run.py`, record in
> `docs/expectation_run/record.md`.
>
> **Not a clean pre-data forecast.** The sub-agent says its forecast draws on remembered published
> Hillstrom results from its training data (M33).
>
> SHA-256 of the draft below (UTF-8, as in the stream): `88758944b56693c7c0d1ee89a255387c5bd6a6418409eb79c56b0ea6eba7373f`

---

# expectation.md

Hillstrom e-mail experiment, run 1. Expectation role.
Model: Claude Opus 5.5 (claude-opus-5-5). Date: Thu 3 Dec 2026. Authorised by Emil on 3 Dec 2026.

Files read: plan.md, data/README.md, design.json, data/hillstrom_codebook.json. No other file was opened. No tool call was blocked.

## Warning: this is not a pure pre-data forecast

I remember published results for this dataset. The Hillstrom challenge from 2008 is widely used in teaching and in uplift-modelling papers and blog posts. I remember these figures, roughly:

- No E-Mail: conversion about 0.6%.
- Mens E-Mail: conversion about 1.2% to 1.3%.
- Womens E-Mail: conversion about 0.9%.
- The men's e-mail did better than the women's e-mail on conversion.

I did not get these figures from the project files. They come from my training data. I cannot forget them, so my forecast below is shaped by them. Read this as "what the model remembers, plus some reasoning", not as an independent guess. My memory could be wrong in the details. I am not sure of the exact decimals.

None of this affects the analyst. Under AGENTS.md the analyst does not read this file.

## Design facts I used (from the four files only)

- Random assignment to three groups, about 21,300 customers each (codebook arm counts).
- Primary outcome: conversion. 1 if the customer bought in the two weeks after the e-mail, else 0.
- Estimand: average effect of each e-mail versus No E-Mail. Measured in percentage points (pp) and as a relative change. Relative change means the effect divided by the No E-Mail conversion rate.
- The codebook says conversion is a rare event.
- About 55% of customers bought men's items last year and about 55% bought women's items. Some bought both.

## Baseline (No E-Mail)

- Rough level: about 0.6% convert.
- Range: 0.4% to 0.9%.
- Reason: conversion is rare. Most people on a retailer's list do not buy in a given two weeks. I also remember a figure near 0.6% (see warning).

## Mens E-Mail versus No E-Mail

- Sign: positive. The e-mail raises conversion.
- Rough size: +0.65 pp. Relative: about +110% (roughly a doubling).
- Range: +0.4 pp to +0.9 pp. Relative: +60% to +160%.
- Reason: an e-mail reminds customers of the shop and gives a reason to visit. On a low base, a small absolute rise is a big relative rise. Men's products may suit both groups of buyers. I also remember this arm being the stronger one (see warning).
- Will the 95% interval exclude zero? Probably yes. With about 21,000 per arm and a base near 0.6%, the standard error of the difference should be near 0.08 to 0.1 pp. That is my estimate from the design, not from data.

## Womens E-Mail versus No E-Mail

- Sign: positive. The e-mail raises conversion.
- Rough size: +0.3 pp. Relative: about +50%.
- Range: +0.1 pp to +0.55 pp. Relative: +15% to +95%.
- Reason: same mechanism as above. I expect a smaller effect than the men's e-mail. I am not sure why it is smaller. One guess is that the women's offer converted fewer of the customers who also buy men's items. My main reason is memory (see warning).
- Will the 95% interval exclude zero? Probably yes, but I am less sure than for the men's e-mail.

## Mens versus Womens

- Not a planned comparison in plan.md section 6. I note only that I expect the men's effect to be larger than the women's. I am not sure the gap is clear of noise.

## What I did not forecast

- Secondary outcomes (visit, spend) and the newbie subgroup were not asked for. I give no forecast for them.

## What would surprise me

- A negative sign for either arm. That could mean labels were swapped (plan.md section 14, S1b), or my memory is wrong.
- A men's effect above +1.2 pp or below +0.2 pp.
- A women's effect larger than the men's effect.

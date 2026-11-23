# Reflection

Status. Skeleton, Thu 12 Nov 2026. Each claim below must point to a logged item in `mistakes.md` or a file in `results/` before the final version (Loop D).

## What went wrong

TODO. One short paragraph per item, grouped by who made the mistake (agent, verifier, me, planning assistant) and by type (data, design, analysis, interpretation, process).

Material so far, from `mistakes.md`.
- M1 to M3, M5 to M7. Planning assistant: misread instruction, wrong scale, a quoted figure not checked, a wrong folder recommendation, a wrong due date, a weak check rule.
- M4, M8. Outcome numbers seen before the expectation step.

## Why

TODO. What the pattern of mistakes says. Draft questions to answer.
- Which mistakes were silent (the output looked fine)?
- Which were caught by a check, which by reading, which by luck?
- For each catch, was it procedure-oriented (read the code) or data-oriented (inspect tables, recompute)? (Gu et al. 2024)

## What it means for relying on an agent

TODO. Tied to the detection and false-alarm rates, the rerun spread, and the hand recomputation. Say what a shop owner can and cannot rely on.

## Contamination statement (draft)

My forecast for Hillstrom is not clean. While the project was being organised, the planning assistant opened the file and wrote per-arm averages into a document, and I saw them in the chat. They were removed from the files the agent reads, but I had seen them. For Cookie Cats, headline retention figures from a public analysis were written into a planning document on 5 Nov, outside the agent folder, and were removed on 12 Nov. I cannot say I did not see them. Both datasets are therefore used as checks of the frozen verifier, not as clean tests of forecasting. The generated data is where the expectation step is tested cleanly.

## Limits of this work

TODO. For example, generated data is simpler than real shops, the thresholds were tuned on my own generator, one student, one model family.

# Reflection

Emil Wara Midtlyng, 20595 Business Analytics, individual AI project. Written 5 Dec 2026 based on a review of the repo's logs (mistakes.md, plan.md, docs/, runs/) and subsequent dictated sections drafted iteratively by me, followed by a final language and style polish using Claude. M-numbers refer to entries in mistakes.md

## 1. What I built, and the scope I chose

The question in plan.md is whether a shop owner with no analyst can trust the verdict on an A/B test when an AI agent did the analysis. To test that I built a tool rather than a single analysis. It runs in Claude Code, which the professor approved in place of OpenCode on 12 Nov.

One command, `/analyse-test`, takes a design and a data file. A fresh analyst sub-agent does the analysis, six deterministic scripts recompute the results from the raw file, the main session writes a report that ends in plain language, and a separate auditor reads the code and the text. The verdict is code, not a model's judgement. VERIFIED means every check passed, and nothing more.

On 3 Dec I chose the full build over a lean version. Looking back, I over-built for the size of the assignment. The verification side was ahead of the analysis for weeks. On 23 Nov the checks had been scored on thousands of generated experiments while the analysis, half the grade, did not exist yet. The full build paid off in one way, since the dry runs found three problems that would have broken the graded runs. It cost me in another. Cookie Cats, the one run that would have shown the tool on a second real dataset, did not fit in the time that was left. So every real-data result in this repo is on Hillstrom.

## 2. What went wrong

mistakes.md has 63 entries. The planner (the separate Claude chat I planned with) is behind 25 of them, the Claude Code agent behind 21, the models inside the runs behind 8, the contract and command I built behind 4, and I am named in only 2, with the auditor, a verifier and the tool one each. The ones that mattered fall into four groups.

**Contamination.** Before any forecast was written, the planner opened the Hillstrom file and wrote per-arm averages into the codebook and into our chat, so my own forecast was not clean (M4). The expectation agent then said its forecast drew on published Hillstrom results it remembered (M33). It forecast about +0.65 percentage points for the men's e-mail, and the result was +0.68. That is evidence of memory, not skill. The analysts recalled results too (M35), and in the Sonnet rerun both the analyst and the auditor reported "numbers recalled". The command stopped as designed, and I decided to continue, before seeing any result of that run (M58).

**Claims wider than the checks.** After run 1 the report said VERIFIED means "the numbers were recomputed from the raw file" and the groups "look alike". The checks recompute only the six main comparisons and test five covariates (M39). Two days later I logged the reason for the Sonnet deviation with the same overclaim, "the checks recompute every reported estimate" (M59). The run 2 and run 3 audits found five more wording gaps (M62). The worst was that run 2's write-up and report gave opposite answers on whether the women's e-mail works differently for new customers.

**Rules that were only instructions.** The plan's first gate mechanism did not enforce what the plan said it enforced (M20). In dry run B the analyst opened the run's copy of the expectation, which only an instruction forbade (M51). It was the dummy file, so nothing leaked, but in run 2 it would have been my Hillstrom forecast. The block is now in the hook, and the hook still has known gaps (a Grep over a whole folder, Bash wildcards).

**Planner prompts as a source of error.** A planner instruction would have made check 5 fail whatever the report said (M38). Another put dataset words ("each e-mail") into tool-level files of a tool meant to be general (M40). The run 2 commit message named the verdict, and run 3's agents read it in the git log, so run 3 was not independent of run 2 (M60). A problem the Orchestrator noted in dry run B was only fixed after dry run C (M61).

## 3. Why it went wrong

The most common cause was describing something from a summary instead of from the thing itself. The agent quoted intake questions "verbatim" and changed one (M30). It took the repo's state from a status document instead of git (M34). It misquoted a sub-agent and then claimed to have fixed the quote (M27). The contract described what check 5 reads from its intent, not from its code (M43). M39 and M59 are the same thing applied to the checks. Each time, the fix was to read the source. That meant the hook log over the agent's account, the verifier's own parser over the contract's description, git over a document.

The second cause is that an instruction is not a control. Almost every rule that lived only in a prompt was broken at some point. Most breaks were harmless, and most were reported by the agent itself (M49, M51). That honesty is why the log exists, but I cannot build on it.

The third cause is the dataset I chose. Hillstrom is public and has been analysed many times, so no model can analyse it blind, and the expectation step cannot be tested on it. That is not a bug in the agent. It is a property of the setup, and I only saw it once the expectation agent told me (M33).

The 2 entries under my name understate my part. I approved every planner proposal and almost every action. Several commits were made before I had read the diff, and the M40 prompt ran in acceptEdits before I caught it. Many of the planner's 25 mistakes passed through me.

## 4. How I found out

Each layer caught a different kind of mistake.

- **The checks.** On held-out generated data they caught 96.7% of the detectable seeded mistakes, flagged 5.2% of clean experiments, and the 95% interval missed the true effect in 6.4% of verified comparisons. In dry run B I negated the headline estimate from a separate terminal, and check_estimators caught it. Two results count against me. Arm sizes that are off (S4a) are caught in 66.7% of cases, below the 75% line I set in plan section 9, and a 52/48 split only in 18.4%. Swapped labels in the data file (S1b) pass as VERIFIED in 93.8% of runs, with the wrong sign in 92.2% of those where the true effect is at least one SE.
- **The auditor.** It caught the planted "two weeks" slip in run 1 (as a note, not a flag), the M39 overclaim, and in dry run A a write-up that led with the arm whose result turned out to be noise.
- **Stop conditions.** The command stopped on a bad run name (M46), on recalled numbers (M58), and on the planted mistake. In that last case the Orchestrator also noticed from file times that `analysis.json` had changed after the analyst finished. Nobody designed that.
- **Dry runs with the truth kept outside the repo.** 11 of 12 intervals covered the true effect (`docs/dry_runs.md`).
- **Three runs and a hand recomputation.** Runs 1 to 3 all report +0.68 percentage points (0.50 to 0.86) for the men's e-mail and +0.31 (0.15 to 0.47) for the women's, all VERIFIED. A standard-library script with no code shared with the repo matched all 14 comparable values to four decimals (`docs/hand_recompute.md`). That script was written by the planner and read and run by me, so it is independent of the agent but not of Claude.
- **Me, reading output.** I caught M19, M22, M23, M34 and M40 by reading what came back instead of trusting the summary.

Testing the tests mattered too. All 51 of my first unit tests passed on the first run, which was the warning sign. Two of them could not fail (M11, M12).

## 5. What this means for relying on the agent

The numbers held up better than the words. In the graded runs no number the checks recompute was wrong. Every real problem was in wording, in framing, or in what the report claimed the checks had covered. If I use an agent for analysis again, I will let it compute and check the computation with separate code, and I will read its prose as a draft written by someone who means well and tends to claim a bit more than they checked.

VERIFIED is narrow. In dry run A an arm had p = 0.020 with a true effect of zero. In dry run C an arm had p = 0.039 with a real effect. The tool cannot tell those two apart and now says so in plain words. A shop owner who reads VERIFIED as "the e-mail works" will sometimes be wrong, and the checks are not built to prevent that.

Agreement between runs is not independence. The three runs used one file, one contaminated expectation, one specification, and run 3 had seen run 2's verdict. They show the numbers reproduce across two models and two run modes. They do not show the answer is right, or that the tool leads to fewer wrong decisions.

So my answer to the plan's question is partly. A shop owner can trust that a VERIFIED number was computed correctly from their file, within what the checks cover, and the report now says which numbers no check recomputes. They should not make the decision on the verdict alone. "Fewer wrong decisions" is not shown. One of my own criteria failed (S4a), and the tool has been run on one real dataset.

Three things I would do differently. Run one rough analysis end to end before building any checks. Choose a real dataset no model is likely to have seen, so that the expectation step can actually be tested. And enforce a rule in code before writing it into the plan as if it were enforced.

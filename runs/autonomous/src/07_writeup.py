"""07_writeup.py - step 6b. Writes results/writeup.md from results/analysis.json and results/subgroup_difference.csv.

Every number comes from those two files (made by 06_analysis_json.py and 05_subgroup.py). Directions and
whether an interval includes zero are derived here in code, not typed as fixed text. Only this script writes
results/writeup.md.
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import pandas as pd

_spec = importlib.util.spec_from_file_location("common", Path(__file__).resolve().parent / "01_common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.set_seed("07_writeup")
design = C.load_design()
A = json.loads((C.RESULTS / "analysis.json").read_text(encoding="utf-8"))
SGD = pd.read_csv(C.RESULTS / "subgroup_difference.csv")

ctrl = design["control_label"]
arms = design["treatment_labels"]                     # design.json order; headline arm is arms[0]
head_arm, head_out = A["headline"]["arm"], A["headline"]["outcome"]
assert head_arm == arms[0] and head_out == design["primary_outcome"]
alpha = A["constants"]["alpha"]
otype = {o["name"]: o["type"] for o in design["outcomes"]}
ounit = {o["name"]: o.get("unit") for o in design["outcomes"]}
order_outcomes = [head_out] + [o["name"] for o in design["outcomes"] if o["name"] != head_out]


def unit(outcome: str) -> str:
    if otype[outcome] == "binary":
        return "percentage points"
    return ounit[outcome] if ounit[outcome] else "in the outcome's own units"


def scale(outcome: str) -> float:
    return 100.0 if otype[outcome] == "binary" else 1.0


def fnum(x: float, outcome: str) -> str:
    return f"{x * scale(outcome):.2f}"


def fsigned(x: float, outcome: str) -> str:
    return f"{x * scale(outcome):+.2f}"


def fp(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def frel(r) -> str:
    return "not defined (control mean is zero)" if r is None else f"{r * 100:+.1f}%"


def flevel(m: float, outcome: str) -> str:
    if otype[outcome] == "binary":
        return f"{m * 100:.2f}%"
    return f"{m:.2f} {unit(outcome)}"


def includes_zero(r) -> bool:
    return r["ci_low"] <= 0 <= r["ci_high"]


def direction(est: float) -> str:
    return "higher" if est > 0 else ("lower" if est < 0 else "no different")


def effect_sentence(outcome: str, arm: str, r: dict) -> str:
    u = unit(outcome)
    return (f"{arm} versus {ctrl}, {outcome}: estimated effect {fsigned(r['estimate'], outcome)} {u}, "
            f"95% interval {fnum(r['ci_low'], outcome)} to {fnum(r['ci_high'], outcome)} {u}, {fp(r['p'])}, "
            f"relative change {frel(r['relative_change'])}.")


def conclusion(outcome: str, arm: str, r: dict) -> str:
    if includes_zero(r):
        return (f"The interval includes zero and p is not below alpha {alpha}. The data are consistent with no "
                f"difference in {outcome} between {arm} and {ctrl}, and with a gap in either direction.")
    side = "below" if r["p"] < alpha else "not below"
    return (f"The interval does not include zero and p is {side} alpha {alpha}. The data are consistent with "
            f"{direction(r['estimate'])} {outcome} under {arm} than under {ctrl}.")


L = []
L.append("# Write-up: e-mail test, run autonomous")
L.append("")
L.append("Every result number here comes from results/analysis.json (made by src/06_analysis_json.py from "
         "src/02 to src/05) or results/subgroup_difference.csv (made by src/05_subgroup.py). This file is made by "
         "src/07_writeup.py. The verdict is in report.md.")
L.append("")
L.append("## The question")
L.append("")
L.append(f"{design['business_question']}")
L.append("")
L.append("## The answer")
L.append("")
L.append(f"The headline comparison is {head_out} for {head_arm} versus {ctrl}. It was fixed before this run by a "
         f"rule (the primary outcome in design.json and the first label in treatment_labels), not chosen from the "
         f"results.")
L.append("")
for arm in arms:
    r = A["outcomes"][head_out]["arms"][arm]
    L.append(f"- {effect_sentence(head_out, arm, r)} {conclusion(head_out, arm, r)}")
L.append("")
L.append("The other outcomes, and the question about new customers, follow below. "
         f"{head_out} is the primary outcome; the others are secondary.")
L.append("")

L.append("## What was tested")
L.append("")
L.append(f"The estimated effect is the average effect of being assigned to each treatment arm versus control "
         f"({' and '.join(f'{a} versus {ctrl}' for a in arms)}). The estimator is the difference in means. The "
         f"standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and "
         f"the line used is alpha 0.05.")
L.append("")
if design.get("assignment") == "random":
    assign_txt = (f"Design.json says assignment was random: customers were put into the arms ({ctrl}, "
                  f"{', '.join(arms)}) at random, so a gap between arms can be read as an estimated effect of the "
                  f"e-mail.")
else:
    assign_txt = (f"Design.json says assignment was {design.get('assignment')!r}, not random. The gaps below are "
                  f"differences between groups only, and no causal claim is made.")
L.append(f"{assign_txt} All {A['rows']['n_used']} rows in the file were "
         f"used ({A['rows']['n_file']} in the file, {A['rows']['n_groups']} groups including control). No outcome "
         f"value was dropped or capped.")
L.append("")
L.append("Terms.")
L.append("")
L.append("- Estimated effect: the average outcome in the arm minus the average outcome in the control group.")
L.append("- Percentage points: the unit of a difference between two percentages.")
L.append("- Relative change: the estimated effect divided by the control group's average, shown as a percent.")
L.append("- 95% interval: the range of values the data are consistent with, at the 95% level.")
L.append("- The p-value says how often a gap at least this large would turn up by chance if the treatment did nothing.")
L.append("- Alpha: the line for p. A p-value below alpha 0.05 is called significant here.")
L.append("")

L.append("## Results by outcome")
L.append("")
for out in order_outcomes:
    role = A["outcomes"][out]["role"]
    L.append(f"### {out} ({role})")
    L.append("")
    for arm in arms:
        r = A["outcomes"][out]["arms"][arm]
        L.append(f"- {effect_sentence(out, arm, r)} Average in {ctrl}: {flevel(r['mean_control'], out)} "
                 f"(n = {r['n_control']}); in {arm}: {flevel(r['mean_arm'], out)} (n = {r['n_arm']}). "
                 f"{conclusion(out, arm, r)}")
    L.append("")
if any(ounit[o] is None and otype[o] != "binary" for o in order_outcomes):
    L.append("Design.json gives no unit for the non-binary outcome, so its numbers are written in the outcome's "
             "own units.")
    L.append("")

L.append("## Balance")
L.append("")
L.append(f"Standardised differences between each arm and {ctrl} on the covariates named in design.json "
         f"(from results/balance.csv, made by src/03_balance.py). The difference in averages is divided by a "
         f"pooled standard deviation that gives both groups equal weight.")
L.append("")
L.append("| covariate | " + " | ".join(f"std_diff {a}" for a in arms) + f" | mean {ctrl} |")
L.append("|---|" + "---|" * (len(arms) + 1))
for cov, b in A["balance"].items():
    L.append(f"| {cov} | " + " | ".join(f"{b['std_diff'][a]:.4f}" for a in arms) + f" | {b['mean_control']:.3f} |")
L.append("")
L.append("The formal balance test is one of the checks. The verdict is in report.md.")
L.append("")

sg = A["subgroup"]
words = {"0": "customers who were not new", "1": "new customers"}
if sg is not None:
    v, so = sg["variable"], sg["outcome"]
    L.append("## Subgroup")
    L.append("")
    L.append(f"Subgroup {v}, outcome {so}. Estimated effect in percentage points (arm minus {ctrl}), within each "
             f"level. Not recomputed by any check.")
    L.append("")
    L.append("| level | arm | n_control | n_arm | estimate | 95% interval | p | relative change |")
    L.append("|---|---|---|---|---|---|---|---|")
    for lv in sg["levels"]:
        for arm in arms:
            r = sg["levels"][lv][arm]
            L.append(f"| {v} = {lv} | {arm} | {r['n_control']} | {r['n_arm']} | {fsigned(r['estimate'], so)} "
                     f"percentage points | {fnum(r['ci_low'], so)} to {fnum(r['ci_high'], so)} percentage points | "
                     f"{fp(r['p'])} | {frel(r['relative_change'])} |")
    L.append("")
    L.append("Added comparison, not fixed in advance (results/subgroup_difference.csv, src/05_subgroup.py): the gap "
             f"between the two levels' estimated effects, level 1 minus level 0, standard error from the two "
             f"levels' standard errors (independent customers).")
    L.append("")
    L.append("| arm | gap (level 1 minus level 0) | 95% interval | p |")
    L.append("|---|---|---|---|")
    for _, row in SGD.iterrows():
        L.append(f"| {row['arm']} | {fsigned(row['difference'], so)} percentage points | "
                 f"{fnum(row['ci_low'], so)} to {fnum(row['ci_high'], so)} percentage points | {fp(row['p'])} |")
    L.append("")

    L.append("## New customers, in words")
    L.append("")
    L.append(f"The plan named {v} (whether a customer was new) as the one subgroup. It did not name the outcome for "
             f"it; this run used {so}, the primary outcome.")
    L.append("")
    for arm in arms:
        parts = []
        for lv in sg["levels"]:
            r = sg["levels"][lv][arm]
            who = words.get(lv, f"level {lv}")
            if includes_zero(r):
                parts.append(f"for {who} the interval includes zero")
            else:
                parts.append(f"for {who} the interval does not include zero and the estimate is "
                             f"{direction(r['estimate'])} than {ctrl}")
        g = SGD[SGD["arm"] == arm].iloc[0]
        gap_zero = g["ci_low"] <= 0 <= g["ci_high"]
        gap_txt = ("the interval for the gap between new customers and the others includes zero, so the data are "
                   "consistent with no difference between them, and with a gap in either direction" if gap_zero else
                   f"the interval for the gap between new customers and the others does not include zero; the "
                   f"estimate for new customers is {direction(g['difference'])}")
        L.append(f"- {arm}: {'; '.join(parts)}. In the added comparison, {gap_txt}.")
    L.append("")
    L.append("The subgroup numbers are in the Subgroup table above. They and the added gap comparison are not "
             "checked by any verifier, and the gap comparison was added in this run, not fixed in advance.")
    L.append("")

L.append("## What the results cannot tell you")
L.append("")
L.append("- No correction was made for testing several arms and outcomes. With several comparisons, one of them "
         "can cross the significance line by chance alone.")
L.append("- The estimates describe the customers in this file and this test window. They may not carry over to "
         "other customers, other e-mails or another time.")
L.append("- Spend includes customers who spent nothing. Its estimated effect mixes whether people bought and how "
         "much they spent when they did.")
L.append("- The subgroup result answers one pre-named split only. Its outcome was not named in advance, and the gap "
         "comparison between new and other customers was added in this run.")
L.append("- An interval that includes zero does not show that there is no difference. It shows that the data "
         "cannot tell the difference from zero.")
L.append("")
L.append("## Next step")
L.append("")
L.append("Not fixed in advance in this test: the outcome for the subgroup (this run used the primary outcome) and "
         "the added comparison of the gap between new and other customers. A next test that wants an answer on new "
         "customers should name that comparison, its outcome and its line before the data come in.")
L.append("")

text = "\n".join(L)
# guard: no size words in the write-up
bad = re.findall(r"\b(small|large|tiny|big|strong|weak|modest|substantial|huge|massive|slight(ly)?|dramatic|"
                 r"proves?|the effect)\b",
                 text.replace("a gap at least this large would turn up", ""),  # fixed contract sentence
                 flags=re.I)
if bad:
    raise SystemExit(f"STOP: forbidden wording in write-up: {bad}")
# guard: no digits in the words-only subgroup section
words_sec = text.split("## New customers, in words")[1].split("## What the results cannot tell you")[0] if sg else ""
if re.search(r"\d", words_sec):
    raise SystemExit("STOP: digits in the subgroup words section")
(C.RESULTS / "writeup.md").write_text(text, encoding="utf-8")
print(f"wrote results/writeup.md ({len(L)} lines)")

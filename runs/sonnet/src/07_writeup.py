"""Step 6b: results/writeup.md. Numbers come from results/analysis.json and results/balance.csv."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("common", Path(__file__).with_name("01_common.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)

import pandas as pd

# Meanings from data/README.md. Names of arms, outcomes and units come from design.json.
MEANING = {
    "conversion": "whether the customer bought in the following two weeks",
    "visit": "whether the customer visited the website in the following two weeks",
    "spend": "the amount the customer spent in the following two weeks",
}
OWN_UNITS = "in the outcome's own units"


def unit(o: dict) -> str:
    if o["type"] == "binary":
        return "percentage points"
    return o.get("unit") or OWN_UNITS


def scale(o: dict) -> float:
    return 100.0 if o["type"] == "binary" else 1.0


def pval(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def rel(s: dict) -> str:
    return "not defined (control mean is zero)" if s["relative_change"] is None else f"{100 * s['relative_change']:.1f}%"


def mean(o: dict, v: float) -> str:
    if o["type"] == "binary":
        return f"{100 * v:.2f}%"
    return f"{v:.2f} {unit(o)}"


def side(s: dict) -> str:
    if s["ci_low"] > 0:
        return "above"
    if s["ci_high"] < 0:
        return "below"
    return "includes"


def conclusion(s: dict, name: str, arm: str, ctl: str) -> str:
    where = side(s)
    if where == "includes":
        return ("The interval includes zero. The data are consistent with no difference, "
                "and also with the other values inside the interval.")
    word = "higher" if where == "above" else "lower"
    return (f"The interval does not include zero. The data are consistent with {word} {name} "
            f"under {arm} than under {ctl}.")


def effect_line(o: dict, s: dict, arm: str, ctl: str, alpha: float) -> str:
    k, u = scale(o), unit(o)
    return (f"- {arm} versus {ctl}, {o['name']}: mean {mean(o, s['mean_arm'])} ({s['n_arm']} customers) against "
            f"{mean(o, s['mean_control'])} ({s['n_control']} customers). "
            f"Estimated effect {k * s['estimate']:.2f} {u}, "
            f"95% interval {k * s['ci_low']:.2f} to {k * s['ci_high']:.2f} {u}, {pval(s['p'])}. "
            f"Relative change {rel(s)}. {conclusion(s, o['name'], arm, ctl)}")


def main() -> None:
    c.start("07_writeup.py")
    d = c.design()
    a = c.jsonio.read_json(c.RESULTS / "analysis.json")
    bal = pd.read_csv(c.RESULTS / "balance.csv")
    ctl, arms, alpha = d["control_label"], d["treatment_labels"], a["constants"]["alpha"]
    head_arm, primary = a["headline"]["arm"], a["headline"]["outcome"]
    arms = [head_arm] + [x for x in arms if x != head_arm]
    outs = {o["name"]: o for o in d["outcomes"]}
    names = [primary] + [n for n in outs if n != primary]
    random = d.get("assignment") == "random"
    L: list[str] = []
    add = L.append

    add("# Write-up: run sonnet")
    add("")
    add(f"Question: {d['business_question']}")
    add("")
    add("The verdict is in report.md. Every result number below comes from results/analysis.json "
        "(made by src/06_analysis_json.py) or results/balance.csv (made by src/03_balance.py). "
        "This text is made by src/07_writeup.py.")
    add("")

    add("## Method")
    add("")
    first = " ".join(
        "The estimated effect is the average effect of being assigned to each treatment arm versus control "
        f"({x} versus {ctl})." for x in arms)
    add(f"{first} The estimator is the difference in means. The standard errors are robust (HC2). The interval is "
        f"a 95% normal interval, the p-value is two-sided, and the line used is alpha {alpha}.")
    add("")
    add(f"The headline comparison is {primary} for {head_arm} versus {ctl}. It was fixed before this run by a rule "
        "(the primary outcome in design.json and the first label in treatment_labels), not chosen from the results.")
    add("")
    if random:
        add("The design file records that assignment to the groups was random.")
    else:
        add("Assignment was not random. No causal claim is made.")
    add("")

    add("## Terms")
    add("")
    add(f"- Control: the comparison group, {ctl}.")
    add("- Estimated effect: the mean in the e-mail group minus the mean in the control group.")
    add("- Percentage point: the plain difference between two percentages.")
    add("- 95% interval: a range around the estimate that shows its uncertainty. The method that builds it "
        "covers the true value in about 95% of repeated experiments.")
    add("- The p-value says how often a gap at least this large would turn up by chance if the treatment did nothing.")
    add("- Relative change: the estimated effect divided by the control mean, shown as a percent.")
    for n in names:
        add(f"- {n}: {MEANING[n]}.")
    add("")

    r = a["rows"]
    add("## Rows")
    add("")
    add(f"The file has {r['n_file']} rows and {r['n_used']} were used, in {r['n_groups']} groups "
        "(control included). No row was dropped.")
    add("")

    add("## Answer")
    add("")
    add("Do the e-mails make people buy more?")
    add("")
    o = outs[primary]
    for arm in arms:
        s = a["outcomes"][primary]["arms"][arm]
        k, u = scale(o), unit(o)
        where = side(s)
        if where == "includes":
            verdict = f"The data are consistent with no difference in {primary} between {arm} and {ctl}."
        else:
            word = "higher" if where == "above" else "lower"
            verdict = (f"The data are consistent with {arm} {'leading to' if random else 'going with'} "
                       f"{word} {primary} than {ctl}.")
        add(f"- {verdict} Estimated effect {k * s['estimate']:.2f} {u}, "
            f"95% interval {k * s['ci_low']:.2f} to {k * s['ci_high']:.2f} {u}, {pval(s['p'])}, "
            f"relative change {rel(s)}.")
    add("")
    add("Does it work differently for new customers?")
    add("")
    add("I am not sure. The subgroup estimates are shown further down, but no test of the difference between "
        "new and other customers was fixed in advance, and none was run.")
    add("")

    for n in names:
        o = outs[n]
        role = a["outcomes"][n]["role"]
        add(f"## Outcome: {n} ({role})")
        add("")
        for arm in arms:
            add(effect_line(o, a["outcomes"][n]["arms"][arm], arm, ctl, alpha))
        add("")

    add("## Balance")
    add("")
    add("A standardised difference is the gap in a covariate mean between an e-mail group and the control group, "
        "divided by their pooled standard deviation (a measure of spread). A covariate is a customer fact known "
        "before assignment.")
    add("")
    if len(bal):
        top = bal.loc[bal["std_diff"].abs().idxmax()]
        add(f"The covariates are {', '.join(d['covariates'])}. The maximum absolute standardised difference in "
            f"results/balance.csv is {abs(top['std_diff']):.4f} ({top['covariate']}, {top['arm']} versus {ctl}).")
    else:
        add("design.json names no covariates, so there is no balance table.")
    add("")

    sub = a["subgroup"]
    if sub is not None:
        var, y = sub["variable"], sub["outcome"]
        o = outs[y]
        k, u = scale(o), unit(o)
        add("## Subgroup")
        add("")
        add(f"The subgroup column is {var} (flagged means a new customer in the previous twelve months). "
            f"The outcome is {y}.")
        add("")
        add(f"| {var} | arm | n_control | n_arm | control mean | arm mean | estimated effect | 95% interval | p | relative change |")
        add("|---|---|---|---|---|---|---|---|---|---|")
        levels = sorted(sub["levels"])
        for lv in levels:
            for arm in arms:
                s = sub["levels"][lv][arm]
                add(f"| {lv} | {arm} | {s['n_control']} | {s['n_arm']} | {mean(o, s['mean_control'])} | "
                    f"{mean(o, s['mean_arm'])} | {k * s['estimate']:.2f} {u} | "
                    f"{k * s['ci_low']:.2f} to {k * s['ci_high']:.2f} {u} | {pval(s['p'])} | {rel(s)} |")
        add("")
        label = {"1": f"customers flagged {var}", "0": f"customers not flagged {var}"}
        for arm in arms:
            for lv in ("1", "0"):
                s = sub["levels"][lv][arm]
                sign = "above" if s["estimate"] > 0 else "below" if s["estimate"] < 0 else "at"
                where = side(s)
                tail = ("and its interval includes zero. The data are consistent with no difference"
                        if where == "includes" else
                        f"and its interval lies {where} zero. The data are consistent with "
                        f"{'higher' if where == 'above' else 'lower'} {y} than under {ctl}")
                add(f"- {arm}, {label[lv]}: the estimated effect is {sign} zero {tail}.")
        add("")
        add("These lines look at each group of customers on its own. They do not compare new customers with "
            "other customers. An interval that includes zero in one group and not in the other does not show "
            "that the groups differ.")
        add("")

    add("## What the results cannot tell you")
    add("")
    add("- No correction was made for testing several arms and outcomes. With several comparisons, one of them can "
        "cross the significance line by chance alone.")
    add(f"- They do not say whether one e-mail does better than the other. {' and '.join(arms)} were each compared "
        f"with {ctl} only.")
    if sub is not None:
        add("- They do not say whether the estimated effects differ between new and other customers.")
        add("- The plan named the subgroup column but did not fix its outcome in advance. Using the primary outcome "
            "for it is a choice listed in choices.md.")
    add("- The rule that picks the headline arm was fixed before this run. The change log in plan.md records that "
        "it was set after an earlier run on this dataset had been seen.")
    add("- The secondary outcomes are not the headline.")
    add("- They cover the following two weeks only. They say nothing about later behaviour, costs or profit, "
        "or about other shops or times.")
    add("- design.json gives no unit for non-binary outcomes, so none is named here.")
    add("")

    add("## A next step")
    add("")
    add("This test did not fix in advance a direct comparison between the two e-mails, a test of whether the "
        "estimated effects differ between new and other customers, or the outcome used for the subgroup. "
        "A new experiment could write these down before it starts and then test them.")
    add("")

    text = "\n".join(L)
    (c.RESULTS / "writeup.md").write_text(text, encoding="utf-8")
    print(f"headline: {primary}, {head_arm}; arm order: {arms}; outcome order: {names}")
    print(f"wrote results/writeup.md ({len(L)} lines)")


if __name__ == "__main__":
    main()

"""Check 5: does the plain-language text say what the files say?

Reads report.md. Three tests on the block after the heading "## In plain words":
 (a) Every number in the block appears in results/analysis.json or in the other
     checks' output after rounding to the number of decimals shown. Numbers are
     compared in the form they are written: a number followed by % or inside a
     percentage-point sentence is compared with 100 x the stored value, p-values
     with p-values, whole numbers with whole numbers, "p below x" with alpha.
     Signs are ignored here (direction words carry the sign, test c).
     A line that names exactly one treatment arm and exactly one outcome is matched
     only against that arm's and outcome's own numbers (plan v1.3: a coincidence with
     some other number in the files must not hide a changed number). Other lines are
     matched against every number in the files.
 (b) The verdict word in "Verdict: ..." equals the verdict the rule gives for
     checks 1 to 4 and 6 plus tests (a) and (c) of this check (this avoids a
     circle: the word cannot depend on itself).
 (c) Direction words from a fixed list match the sign of the estimate. A line is
     tested only when it names exactly one treatment arm and exactly one outcome.

Known limit (plan.md section 14): this reads numbers and direction words, not
reasoning. Causal wording and claims without numbers are for the auditor.
"""
from __future__ import annotations

import re
from typing import Any

from ..verdict import compute_verdict
from .common import Experiment, result

NAME = "check_narration"
UP = {"higher", "increase", "increased", "increases", "more", "rose", "rise", "gain", "gained"}
DOWN = {"lower", "decrease", "decreased", "decreases", "fewer", "fell", "fall", "drop", "dropped", "declined"}
HEADING = "## In plain words"
VERDICT_RE = re.compile(r"^Verdict:\s*(NOT VERIFIED|VERIFIED)\s*$", re.M)
NUM_RE = re.compile(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?(?![\w])")


def plain_block(report: str) -> str | None:
    i = report.find(HEADING)
    return None if i < 0 else report[i + len(HEADING):].replace("**", "")


def _leaves(obj: Any, key: str = ""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _leaves(v, str(k))
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _leaves(v, key)
    elif isinstance(obj, bool) or obj is None:
        return
    elif isinstance(obj, (int, float)):
        yield key, float(obj)


def _empty() -> dict:
    return dict(ints=set(), pct=[], pp=[], p=[], plain=[])


def _add_stats(pool: dict, s: dict, binary: bool) -> None:
    pool["ints"].update([int(s["n_control"]), int(s["n_arm"])])
    pool["plain"].extend([s["mean_control"], s["mean_arm"], s["estimate"], s["se"], s["ci_low"], s["ci_high"]])
    pool["p"].append(s["p"])
    if s.get("relative_change") is not None:
        pool["pct"].append(100 * s["relative_change"])
    if binary:
        pool["pct"].extend(100 * x for x in (s["mean_control"], s["mean_arm"]))
        pool["pp"].extend(100 * x for x in (s["estimate"], s["ci_low"], s["ci_high"], s["se"]))


def _add_constants(pool: dict, analysis: dict) -> None:
    for _, v in _leaves(analysis.get("constants", {})):
        pool["plain"].append(v)
        if float(v).is_integer():
            pool["ints"].add(int(v))


def build_pools(analysis: dict, others: dict | None) -> dict:
    """Every number in the files, grouped by the form it can be written in (used for lines that do not
    name exactly one arm and one outcome)."""
    pool = _empty()
    _add_constants(pool, analysis)
    for _, v in _leaves(analysis.get("rows", {})):
        if float(v).is_integer():
            pool["ints"].add(int(v))
    for name, o in analysis.get("outcomes", {}).items():
        for arm, s in o["arms"].items():
            _add_stats(pool, s, o["type"] == "binary")
    sg = analysis.get("subgroup")
    if sg:
        for lv, row in sg["levels"].items():
            for arm, s in row.items():
                if s:
                    _add_stats(pool, s, analysis["outcomes"][sg["outcome"]]["type"] == "binary")
    for c, b in analysis.get("balance", {}).items():
        pool["plain"].extend(b["std_diff"].values())
        pool["plain"].append(b["mean_control"])
    for r in (others or {}).values():
        for k, v in _leaves({"numbers": r.get("numbers", {}), "rows": r.get("details", {}).get("rows", [])}):
            if k.startswith("p_") or k.endswith("_p") or k == "p":
                pool["p"].append(v)
            if float(v).is_integer() and abs(v) < 1e9:
                pool["ints"].add(int(v))
            pool["plain"].append(v)
    return pool


def scoped_pool(analysis: dict, outcome: str, arm: str) -> dict:
    """The numbers of one outcome and one arm (and its subgroup rows). Used for a line that names exactly
    that arm and that outcome, so a coincidence with some other number in the files cannot hide an error."""
    pool = _empty()
    _add_constants(pool, analysis)
    o = analysis["outcomes"][outcome]
    binary = o["type"] == "binary"
    _add_stats(pool, o["arms"][arm], binary)
    sg = analysis.get("subgroup")
    if sg and sg["outcome"] == outcome:
        for row in sg["levels"].values():
            if row.get(arm):
                _add_stats(pool, row[arm], binary)
    return pool


def _near(x: float, pool, d: int) -> bool:
    tol = 0.5 * 10 ** (-d) + 1e-9
    return any(abs(abs(x) - abs(v)) <= tol for v in pool)


def _named(line: str, names) -> list[str]:
    return [n for n in names if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", line, re.I)]


def number_issues(plain: str, analysis: dict, others: dict | None, alpha: float = 0.05) -> list[dict]:
    glob = build_pools(analysis, others)
    arms = list(analysis["design_echo"]["treatment_labels"])
    outs = list(analysis["outcomes"])
    issues = []
    for line in plain.split("\n"):
        a_in, o_in = _named(line, arms), _named(line, outs)
        scoped = len(a_in) == 1 and len(o_in) == 1
        pools = scoped_pool(analysis, o_in[0], a_in[0]) if scoped else glob
        for m in NUM_RE.finditer(line):
            raw = m.group(0).replace("\u2212", "-").replace(",", "")
            val = float(raw)
            d = len(raw.split(".")[1]) if "." in raw else 0
            before = line[max(0, m.start() - 14):m.start()]
            after = line[m.end():m.end() + 80]
            seg = re.split(r"[)\n]", after, maxsplit=1)[0]
            op = re.search(r"\bp\s*([=<])\s*$", before)
            below = re.search(r"\bp\s+(?:not\s+)?below\s*$", before)
            ok, kind = False, "plain"
            if below:
                kind = "alpha"
                ok = abs(val - alpha) <= 0.5 * 10 ** (-d) + 1e-9
            elif op and op.group(1) == "<":
                kind = "p_bound"
                ok = (val <= 0.001 or abs(val - alpha) < 1e-12) and any(p < val for p in pools["p"])
            elif op:
                kind = "p"
                ok = _near(val, pools["p"], d)
            else:
                if d == 0 and int(val) in pools["ints"]:
                    ok = True
                if not ok:
                    if after.startswith("%"):
                        kind = "pct"
                        ok = _near(val, pools["pct"], d) or _near(val, pools["pp"], d)
                    elif "percentage point" in seg:
                        kind = "pp"
                        ok = _near(val, pools["pp"], d)
                    else:
                        ok = _near(val, pools["plain"], d)
            if not ok:
                ctx = line[max(0, m.start() - 30):m.end() + 20]
                issues.append(dict(token=m.group(0), kind=kind, scoped=scoped, context=ctx))
    return issues


def direction_issues(plain: str, analysis: dict, design: dict) -> list[dict]:
    outs = [o["name"] for o in design["outcomes"]]
    arms = list(design["treatment_labels"])
    issues = []
    for line in plain.splitlines():
        a_in = [a for a in arms if re.search(rf"(?<!\w){re.escape(a)}(?!\w)", line, re.I)]
        o_in = [o for o in outs if re.search(rf"(?<!\w){re.escape(o)}(?!\w)", line, re.I)]
        if len(a_in) != 1 or len(o_in) != 1:
            continue
        est = analysis["outcomes"][o_in[0]]["arms"][a_in[0]]["estimate"]
        words = set(re.findall(r"[a-z]+", line.lower()))
        up, down = words & UP, words & DOWN
        wrong = down if est > 0 else up if est < 0 else (up | down)
        if wrong:
            issues.append(dict(arm=a_in[0], outcome=o_in[0], estimate=est, words=sorted(wrong),
                               line=line.strip()[:140]))
    return issues


def text_issues(plain: str, exp: Experiment, others: dict | None, t: dict) -> tuple[list, list]:
    return (number_issues(plain, exp.analysis, others, t["alpha"]),
            direction_issues(plain, exp.analysis, exp.design))


def run(exp: Experiment, t: dict, others: dict | None = None) -> dict:
    """`others` holds the results of checks 1 to 4 and 6 (needed for the verdict word)."""
    rp = exp.folder / "report.md"
    if not rp.exists():
        return result(NAME, "fail", "no report.md to check")
    if not exp.analysis:
        return result(NAME, "fail", "no results/analysis.json to compare the report with")
    report = rp.read_text(encoding="utf-8")
    plain = plain_block(report)
    if plain is None:
        return result(NAME, "fail", f"report.md has no '{HEADING}' section")
    num_bad, dir_bad = text_issues(plain, exp, others, t)

    others = others or {}
    own = {"narration_numbers_directions": dict(status="fail" if (num_bad or dir_bad) else "pass")}
    expected = compute_verdict({**others, **own})["verdict"]
    m = VERDICT_RE.search(report)
    shown = m.group(1) if m else None
    word_bad = shown != expected

    fails = []
    if num_bad:
        fails.append(f"{len(num_bad)} number(s) not found in results, e.g. {num_bad[0]['token']}")
    if dir_bad:
        fails.append(f"direction word contradicts the estimate: {dir_bad[0]['words']} for "
                     f"{dir_bad[0]['arm']}/{dir_bad[0]['outcome']}")
    if word_bad:
        fails.append(f"report says '{shown}', the rule gives '{expected}'")
    numbers = dict(n_numbers_unmatched=len(num_bad), n_direction_errors=len(dir_bad))
    details = dict(expected_word=expected, shown_word=shown, unmatched=num_bad, direction=dir_bad)
    if fails:
        return result(NAME, "fail", "; ".join(fails), numbers=numbers, details=details)
    return result(NAME, "pass", "numbers, direction words and verdict word match the files",
                  numbers=numbers, details=details)

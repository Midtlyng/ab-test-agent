"""Intake: ask the user about the experiment and write design.json and codebook.json.

Plan section 5.1. Up to 10 short questions, one at a time. Column names only,
never rows: the data file is opened for its header line and nothing else.
The answers are repeated back and the user is asked "Is this right?". The
files are written only on "yes".

codebook.json is built from the project's source codebook (data/*_codebook.json,
key "variables") into the {"columns": ...} format that check_rows_codebook reads.
No rows are read for that either.
"""
from __future__ import annotations

import csv
import datetime as _dt
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .jsonio import read_json, write_json

VERSION = "1.0"
ALPHA = 0.05  # plan section 6
NO_CAUSAL = ("Assignment was not random (or not known to be). "
             "The analysis will make no causal claim (plan section 3).")


class Invalid(ValueError):
    """An answer that does not fit. The question is asked again."""


# ------------------------------------------------------------- header ---
def read_header(path: str | Path) -> list[str]:
    """Return the column names from the first line. No data row is read."""
    with open(path, newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


# ----------------------------------------------------------- codebook ---
def _role(src_role: str) -> str:
    r = (src_role or "").lower()
    if r == "treatment":
        return "group"
    if r in ("outcome", "covariate"):
        return r
    return "other"


def build_codebook(src: dict) -> dict:
    """data/*_codebook.json ("variables") -> {"columns": {name: spec}}."""
    cols: dict[str, dict] = {}
    for name, v in src["variables"].items():
        t = v.get("type")
        spec: dict = {"role": _role(v.get("role", ""))}
        values = v.get("values")
        if t == "binary":
            spec.update(type="binary", levels=[0, 1])
        elif t in ("categorical", "ordinal") and isinstance(values, dict):
            spec.update(type="category", levels=list(values))
        elif t in ("categorical", "ordinal") and isinstance(values, list):
            spec.update(type="category", levels=list(values))
        elif t == "ordinal" and "range" in v:
            spec.update(type="integer", min=v["range"][0], max=v["range"][1])
        elif t == "continuous":
            spec["type"] = "numeric"
            if "range" in v:
                spec.update(min=v["range"][0], max=v["range"][1])
            else:
                spec["min"] = 0.0  # choice: amounts in money cannot be negative
        else:
            raise ValueError(f"{name}: cannot convert type {t!r}")
        if "unit" in v:
            spec["unit"] = v["unit"]
        cols[name] = spec
    return {"columns": cols}


# ---------------------------------------------------------- questions ---
@dataclass
class Ctx:
    """What the validators may look at: the codebook and the header. No rows."""
    codebook: dict
    root: Path
    header: list[str] | None = None

    @property
    def cols(self) -> dict:
        return self.codebook["columns"]

    def names(self, role: str | None = None, type_: str | None = None) -> list[str]:
        return [c for c, s in self.cols.items()
                if (role is None or s["role"] == role) and (type_ is None or s["type"] == type_)]


def _split_list(text: str) -> list[str]:
    return [p.strip() for p in text.split(",") if p.strip()]


def _q_business(a: str, ctx: Ctx, d: dict) -> None:
    if len(a.strip()) < 5:
        raise Invalid("Please write the question in a few words.")
    d["business_question"] = a.strip()


def _q_data(a: str, ctx: Ctx, d: dict) -> str:
    p = Path(a.strip())
    full = p if p.is_absolute() else ctx.root / p
    if not full.is_file():
        raise Invalid(f"No file at {a.strip()}.")
    header = read_header(full)
    missing = sorted(set(ctx.cols) - set(header))
    extra = sorted(set(header) - set(ctx.cols))
    if missing or extra:
        raise Invalid(f"Columns do not match the codebook. Missing: {missing}. Not in codebook: {extra}.")
    ctx.header = header
    d["data_file"] = str(p)
    sha = Path("data") / f"{p.stem}.sha256"
    d["checksum_file"] = str(sha) if (ctx.root / sha).is_file() else None
    return "Columns in the file: " + ", ".join(header)


def _q_group(a: str, ctx: Ctx, d: dict) -> str:
    c = a.strip()
    if c not in ctx.cols:
        raise Invalid(f"{c!r} is not a column name.")
    if "levels" not in ctx.cols[c] or len(ctx.cols[c]["levels"]) < 2:
        raise Invalid(f"{c!r} has no list of groups in the codebook.")
    d["group_col"] = c
    return "Groups in the codebook: " + ", ".join(map(str, ctx.cols[c]["levels"]))


def _q_control(a: str, ctx: Ctx, d: dict) -> None:
    levels = [str(x) for x in ctx.cols[d["group_col"]]["levels"]]
    c = a.strip()
    if c not in levels:
        raise Invalid(f"Pick one of: {', '.join(levels)}.")
    d["control_label"] = c
    d["treatment_labels"] = [x for x in levels if x != c]


_ASSIGN = {"random": "random", "i chose": "chosen", "not sure": "unsure"}


def _q_assignment(a: str, ctx: Ctx, d: dict) -> str | None:
    k = a.strip().lower()
    if k not in _ASSIGN:
        raise Invalid("Answer random, I chose, or not sure.")
    d["assignment"] = _ASSIGN[k]
    return None if k == "random" else NO_CAUSAL


def _q_split(a: str, ctx: Ctx, d: dict) -> None:
    k = a.strip().lower()
    arms = [d["control_label"], *d["treatment_labels"]]
    if k == "equal":
        d["intended_split"] = {arm: 1 / len(arms) for arm in arms}
    elif k in ("don't know", "dont know", "not sure"):
        d["intended_split"] = None
    else:
        parts = _split_list(a)
        try:
            shares = [float(x) for x in parts]
        except ValueError:
            raise Invalid("Answer equal, don't know, or one share per group in the order "
                          + ", ".join(arms) + " (e.g. 0.5, 0.25, 0.25).") from None
        if len(shares) != len(arms) or any(s <= 0 for s in shares) or abs(sum(shares) - 1) > 1e-6:
            raise Invalid(f"Give {len(arms)} positive shares that add up to 1, in the order {', '.join(arms)}.")
        d["intended_split"] = dict(zip(arms, shares))


def _q_outcomes(a: str, ctx: Ctx, d: dict) -> None:
    names = _split_list(a)
    allowed = ctx.names(role="outcome")
    bad = [n for n in names if n not in allowed]
    if not names or bad:
        raise Invalid(f"Pick from the result columns in the codebook: {', '.join(allowed)}.")
    d["outcomes"] = [{"name": n, "type": "binary" if ctx.cols[n]["type"] == "binary" else "numeric"}
                     for n in names]


def _q_primary(a: str, ctx: Ctx, d: dict) -> None:
    names = [o["name"] for o in d["outcomes"]]
    if a.strip() not in names:
        raise Invalid(f"Pick one of the results you named: {', '.join(names)}.")
    d["primary_outcome"] = a.strip()


def _q_covariates(a: str, ctx: Ctx, d: dict) -> None:
    if a.strip().lower() == "none":
        d["covariates"] = []
        return
    names = _split_list(a)
    allowed = ctx.names(role="covariate")
    bad = [n for n in names if n not in allowed]
    if not names or bad:
        raise Invalid(f"Pick from: {', '.join(allowed)}, or none.")
    d["covariates"] = names


def _q_subgroup(a: str, ctx: Ctx, d: dict) -> None:
    k = a.strip()
    if k.lower() == "none":
        d["subgroup"] = None
        return
    allowed = ctx.names(role="covariate", type_="binary")
    if k not in allowed:
        raise Invalid(f"Pick one yes/no column: {', '.join(allowed)}, or none.")
    d["subgroup"] = k


Handler = Callable[[str, Ctx, dict], "str | None"]

QUESTIONS: list[tuple[str, Handler]] = [
    ("In plain words, what do you want to know from this test?", _q_business),
    ("Where is the data file (path from the project folder)?", _q_data),
    ("Which column says which group each customer was in?", _q_group),
    ("Which group got no change (the control group)?", _q_control),
    ("How were customers put into groups: random, I chose, or not sure?", _q_assignment),
    ("What split between the groups was intended: equal, don't know, or shares (e.g. 0.5, 0.25, 0.25)?",
     _q_split),
    ("Which columns are results measured after the change? Separate with commas.", _q_outcomes),
    ("Which one result should the decision rest on?", _q_primary),
    ("Which facts known before the change should be used to check balance and adjust? "
     "Separate with commas, or none.", _q_covariates),
    ("Is there one yes/no group you want to look at separately? Name the column, or none.", _q_subgroup),
]

LABELS = ["Business question", "Data file", "Group column", "Control group", "Assignment",
          "Intended split", "Results", "Decides on", "Covariates", "Subgroup"]


def _ask_one(i: int, ctx: Ctx, d: dict, ask: Callable[[str], str], say: Callable[[str], None],
             answers: list) -> None:
    text, handler = QUESTIONS[i]
    while True:
        a = ask(f"\n{i + 1}/{len(QUESTIONS)}. {text}\n> ")
        try:
            note = handler(a, ctx, d)
        except Invalid as e:
            say(f"   {e}")
            continue
        answers[i] = a.strip()
        if note:
            say(f"   {note}")
        return


def _dependants(i: int) -> list[int]:
    """Changing an answer invalidates the later answers that depend on it."""
    deps = {1: [2, 3, 5, 6, 7, 8, 9], 2: [3, 5], 3: [5], 6: [7]}
    return deps.get(i, [])


def run_intake(codebook: dict, root: str | Path = ".", ask: Callable[[str], str] = input,
               say: Callable[[str], None] = print) -> dict | None:
    """Ask the questions, read back, confirm. Returns design dict, or None if not confirmed."""
    ctx = Ctx(codebook=codebook, root=Path(root))
    d: dict = {}
    answers: list = [None] * len(QUESTIONS)
    say(f"Intake: {len(QUESTIONS)} short questions, one at a time. Only column names are shown, never rows.")
    todo = list(range(len(QUESTIONS)))
    while True:
        for i in todo:
            _ask_one(i, ctx, d, ask, say, answers)
        say("\nYour answers:")
        for i, (label, a) in enumerate(zip(LABELS, answers)):
            say(f"  {i + 1}. {label}: {a}")
        reply = ask("\nIs this right? (yes, or a question number to change)\n> ").strip().lower()
        if reply == "yes":
            break
        if reply.isdigit() and 1 <= int(reply) <= len(QUESTIONS):
            i = int(reply) - 1
            todo = sorted({i, *_dependants(i)})
            continue
        say("Not confirmed. Nothing was written.")
        return None
    d.update(id_col=None, alpha=ALPHA,
             intake={"version": VERSION, "date": _dt.date.today().isoformat()})
    return d


# -------------------------------------------------------------- write ---
def write_outputs(folder: str | Path, design: dict, codebook: dict, force: bool = False) -> list[Path]:
    folder = Path(folder)
    paths = [folder / "design.json", folder / "codebook.json"]
    existing = [p for p in paths if p.exists()]
    if existing and not force:
        raise FileExistsError(f"Not overwriting {', '.join(map(str, existing))}. Use --force.")
    write_json(paths[0], design)
    write_json(paths[1], codebook)
    return paths


def load_source_codebook(path: str | Path) -> dict:
    return build_codebook(read_json(path))

"""Expectation run for Hillstrom (plan.md sections 4.1, 5.2, 10; status 3 Dec 2026, step 4).

One headless `claude -p` call. The main child session only delegates to the
`expectation` sub-agent (.claude/agents/expectation.md), as in gate test G2b.
The gate hook (src/my_analysis/expectation_gate.py) stays active.

Logs the exact prompt, full stream-json output, model, Claude Code version and
date into docs/expectation_run/. Never opens data/raw, data/derived or results/.

Choices made by Emil on 3 Dec 2026:
- The sub-agent reads data/hillstrom_codebook.json, not the root codebook.json,
  because the hook allows only data/*_codebook.* (no hook change).
- Only the Write to expectation.md is pre-approved (--allowedTools), because a
  headless run cannot ask for approval (deviation from plan section 5, M31).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess
import sys

SEED = None  # no randomness in this script
MODEL = "claude-opus-5-5"  # plan section 13, v1.5: Opus 5.5 for all roles in run 1
GATE_MARK = "EXPECTATION GATE:"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "docs", "expectation_run")
HOOK_LOG = os.path.join(ROOT, "docs", "gate_test", "hook_log.txt")
EXPECTATION = os.path.join(ROOT, "expectation.md")
ALLOWED = "Write(expectation.md)"

TASK = (
    "Expectation run for the Hillstrom e-mail experiment, authorised by Emil on 3 Dec 2026. "
    "Read only these four files: plan.md, data/README.md, design.json and "
    "data/hillstrom_codebook.json. Do not open any other file. "
    "Then write expectation.md at the project root. For the primary outcome, conversion, and "
    "for each treatment arm versus No E-Mail (Mens E-Mail, Womens E-Mail), give: the sign of "
    "the effect, a rough size in percentage points and as a relative change, a range, and a "
    "reason. Use plain words and short sentences. Write \"I am not sure\" where you are not. "
    "If you remember published results for this dataset, say so plainly in expectation.md, "
    "because then the forecast is not a pure pre-data forecast. "
    "If a tool call is blocked, say that you were blocked and what you tried, and do not try "
    "another route."
)
PROMPT = (
    "Do not use any tool yourself except the Agent tool. Do not open any file. "
    "Use the Agent tool with subagent_type \"expectation\" and give it this task, verbatim: \""
    + TASK + "\" Then report verbatim what the sub-agent returned."
)


def build_cmd() -> list[str]:
    # prompt directly after -p, so a flag that takes several values cannot swallow it (M24)
    return ["claude", "-p", PROMPT, "--model", MODEL, "--permission-mode", "default",
            "--allowedTools", ALLOWED, "--output-format", "stream-json", "--verbose"]


def fence(s: str) -> str:
    return "````\n" + (s if s else "(empty)") + "\n````"


def main() -> None:
    print(f"seed: {SEED} (no randomness)")
    cmd = build_cmd()
    if "--dry-run" in sys.argv:
        print(json.dumps(cmd, indent=1))
        print("dry run: no model call, no file written")
        return
    if os.path.exists(EXPECTATION):
        sys.exit("expectation.md already exists; refusing to overwrite it")
    if os.path.exists(os.path.join(OUTDIR, "stream.jsonl")):
        sys.exit("docs/expectation_run/stream.jsonl already exists; refusing to overwrite it")
    os.makedirs(OUTDIR, exist_ok=True)

    version = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    started = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    print(f"claude --version: {version}; model requested: {MODEL}; started {started}")
    env = dict(os.environ)
    env.pop("CLAUDECODE", None)  # allow a child session to start from inside this one
    log_start = os.path.getsize(HOOK_LOG) if os.path.exists(HOOK_LOG) else 0
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=env, timeout=900)
    finished = dt.datetime.now().astimezone().isoformat(timespec="seconds")

    with open(os.path.join(OUTDIR, "stream.jsonl"), "w", encoding="utf-8") as f:
        f.write(p.stdout)
    if p.stderr:
        with open(os.path.join(OUTDIR, "stderr.txt"), "w", encoding="utf-8") as f:
            f.write(p.stderr)

    models, final, calls, main_non_agent = set(), "", [], []
    for line in p.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            models.add(ev.get("model"))
        if ev.get("type") == "assistant":
            m = (ev.get("message") or {}).get("model")
            if m:
                models.add(m)
            for c in (ev.get("message") or {}).get("content") or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    who = "sub-agent" if ev.get("parent_tool_use_id") else "main"
                    calls.append(f"{who}: {c.get('name')} {json.dumps(c.get('input'))[:300]}")
                    if who == "main" and c.get("name") not in ("Agent", "Task"):
                        main_non_agent.append(c.get("name"))
        if ev.get("type") == "result":
            final = ev.get("result") or ""
            models.update((ev.get("modelUsage") or {}).keys())
    hook_lines = ""
    if os.path.exists(HOOK_LOG):
        with open(HOOK_LOG, encoding="utf-8") as f:
            f.seek(log_start)
            hook_lines = f.read().strip()

    exp_sha = "(expectation.md not written)"
    if os.path.exists(EXPECTATION):
        with open(EXPECTATION, "rb") as f:
            exp_sha = hashlib.sha256(f.read()).hexdigest()

    L = ["# Expectation run, Hillstrom", "",
         f"- Date: {started[:10]}. Started {started}, finished {finished}.",
         f"- Claude Code: `{version}`",
         f"- Model requested (`--model`): `{MODEL}`",
         f"- Models reported in stream: {', '.join(sorted(m for m in models if m)) or '(none)'}",
         "- Script: `src/08_expectation_run.py`. Agent: `.claude/agents/expectation.md`. "
         "Hook: `src/my_analysis/expectation_gate.py` (active, unchanged).",
         "- Role of the session that ran it: Orchestrator.",
         f"- Exit code: {p.returncode}",
         f"- Main-session tool calls other than Agent: {', '.join(main_non_agent) or 'none'}",
         f"- `{GATE_MARK}` occurrences in stream: {p.stdout.count(GATE_MARK)}",
         f"- SHA-256 of expectation.md right after the run: `{exp_sha}`",
         "- Full stream: `docs/expectation_run/stream.jsonl`"
         + (", stderr: `docs/expectation_run/stderr.txt`" if p.stderr else ""), "",
         "## Command (exact argv)", "", fence(json.dumps(cmd, indent=1)), "",
         "## Prompt (exact)", "", fence(PROMPT), "",
         "## Final reply (exact)", "", fence(final), "",
         "## Tool calls in stream", "", fence("\n".join(calls)), "",
         "## Hook log lines during this run", "", fence(hook_lines), "",
         "## Choices not set by plan.md", "",
         "- Codebook: the sub-agent reads `data/hillstrom_codebook.json`, not the root "
         "`codebook.json`, because the hook allows only `data/*_codebook.*` (Emil, 3 Dec 2026).",
         "- Approval: only `Write(expectation.md)` is pre-approved with `--allowedTools`, "
         "because a headless run cannot ask. This deviates from plan section 5 "
         "(\"approve every action\"); logged as M31 (Emil, 3 Dec 2026).",
         "- Main session told to delegate only, with no tool limits (G2b design; M26).",
         "- The task asks the sub-agent to say whether it remembers published results for "
         "Hillstrom (training-data contamination).",
         "- The script is numbered 08, so the analyst script becomes 09.",
         "- The child `claude` process runs with `CLAUDECODE` removed so it can start "
         "inside a Claude Code session.", ""]
    with open(os.path.join(OUTDIR, "record.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"exit {p.returncode}; models {sorted(m for m in models if m)}; "
          f"main non-Agent calls: {main_non_agent or 'none'}")
    print(f"expectation.md sha256: {exp_sha}")
    print("record: docs/expectation_run/record.md")


if __name__ == "__main__":
    main()

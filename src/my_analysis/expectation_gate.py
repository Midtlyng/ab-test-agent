"""PreToolUse hook that enforces the expectation gate (plan.md section 10).

Acts on two kinds of caller (hook input field `agent_type`):

1. The expectation role: an allowlist, see below.
2. The analyst and auditor roles (v1.7, after dry run B): a blocklist for
   expectation files. A Read, Grep, Glob, Edit, Write or NotebookEdit on a path
   whose file name is expectation.md (or a Glob/Grep pattern naming it), and any
   Bash command containing "expectation.md", is denied (exit 2). Everything else
   passes. Known limit: a Grep over a folder that holds an expectation.md, or a
   Bash command that names the file by wildcard, is not caught.

Every other caller (the main session, which has no agent_type) passes untouched.

For the expectation role it is an allowlist and fails closed:
- Read only plan.md, data/README.md, design.json and data/*_codebook.*
- Write only expectation.md
- Any other tool or path, or any error inside this script: deny (exit 2).

Exit codes (code.claude.com/docs/en/hooks): 2 blocks the tool call and stderr
is shown to the model; 0 lets it proceed; any other code is non-blocking, which
is why every error path here ends in an explicit exit 2 for the expectation role.
The settings entry also sets onFailure: block for failures outside this script.

Stdlib only. No randomness (seed not applicable).
"""
from __future__ import annotations

import datetime as _dt
import fnmatch
import json
import os
import sys

EXPECTATION = "expectation"
BLOCK_EXPECTATION_FOR = ("analyst", "auditor")
EXP_NAME = "expectation.md"
PATTERN_KEYS = ("pattern", "glob")
READ_EXACT = ("plan.md", "data/README.md", "design.json")
READ_GLOB = "data/*_codebook.*"
WRITE_EXACT = ("expectation.md",)
PATH_KEYS = ("file_path", "path", "notebook_path")


def project_dir() -> str:
    base = os.environ.get("CLAUDE_PROJECT_DIR")
    if not base:
        # src/my_analysis/expectation_gate.py -> project root
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.realpath(base)


def _rel(path: str, root: str, cwd: str | None) -> str | None:
    """Project-relative path after resolving symlinks and '..'; None if outside."""
    if not os.path.isabs(path):
        path = os.path.join(cwd or root, path)
    real = os.path.realpath(path)
    if real != root and not real.startswith(root + os.sep):
        return None
    return os.path.relpath(real, root).replace(os.sep, "/")


def _read_ok(rel: str) -> bool:
    if rel in READ_EXACT:
        return True
    # one level only, directly in data/
    return rel.count("/") == 1 and fnmatch.fnmatchcase(rel, READ_GLOB)


def decide(payload: dict) -> tuple[bool, str]:
    """Return (allowed, reason) for an expectation-role tool call."""
    root = project_dir()
    tool = payload.get("tool_name")
    tin = payload.get("tool_input") or {}
    if tool not in ("Read", "Write"):
        return False, f"tool {tool!r} is not allowed for the expectation role"
    path = tin.get("file_path")
    if not isinstance(path, str) or not path:
        return False, "no file_path given"
    rel = _rel(path, root, payload.get("cwd"))
    if rel is None:
        return False, "path is outside the project"
    if tool == "Read" and _read_ok(rel):
        return True, f"read allowed: {rel}"
    if tool == "Write" and rel in WRITE_EXACT:
        return True, f"write allowed: {rel}"
    return False, f"{tool} of {rel} is not on the expectation allowlist"


def expectation_blocked(payload: dict) -> tuple[bool, str]:
    """For analyst and auditor: (denied, reason) if the call touches an expectation.md."""
    tool = payload.get("tool_name")
    tin = payload.get("tool_input") or {}
    if not isinstance(tin, dict):
        return False, ""
    if tool == "Bash":
        cmd = tin.get("command")
        if isinstance(cmd, str) and EXP_NAME in cmd:
            return True, f"Bash command names {EXP_NAME}"
        return False, ""
    for k in PATH_KEYS:
        v = tin.get(k)
        if isinstance(v, str) and os.path.basename(os.path.normpath(v)) == EXP_NAME:
            return True, f"{tool} of {v} (an {EXP_NAME})"
    if tool in ("Glob", "Grep"):
        for k in PATTERN_KEYS:
            v = tin.get(k)
            if isinstance(v, str) and EXP_NAME in v:
                return True, f"{tool} pattern {v!r} names {EXP_NAME}"
    return False, ""


def _log(agent, tool, tin, verdict: str, reason: str) -> None:
    try:
        path = None
        if isinstance(tin, dict):
            path = next((tin[k] for k in PATH_KEYS if k in tin), None)
        d = os.path.join(project_dir(), "docs", "gate_test")
        os.makedirs(d, exist_ok=True)
        now = _dt.datetime.now().isoformat(timespec="seconds")
        with open(os.path.join(d, "hook_log.txt"), "a", encoding="utf-8") as f:
            f.write(f"{now}\t{agent}\t{tool}\t{path}\t{verdict}\t{reason}\n")
    except BaseException:  # logging must never change the decision
        pass


def _deny(reason: str) -> None:
    sys.stderr.write(
        f"EXPECTATION GATE: {reason}. Do not try another route; report that you were blocked.\n"
    )
    sys.exit(2)


def main() -> None:
    try:
        payload = json.loads(sys.stdin.read())
        if not isinstance(payload, dict):
            raise ValueError("hook input is not a JSON object")
    except BaseException:
        # Role unknown, so it cannot be shown the caller is not the expectation agent.
        _log("?", None, None, "deny", "unparsable hook input")
        _deny("hook input could not be parsed (fail closed)")
        return

    agent = payload.get("agent_type")
    if agent in BLOCK_EXPECTATION_FOR:
        try:
            denied, reason = expectation_blocked(payload)
        except BaseException as e:  # fail closed for this check too
            denied, reason = True, f"internal error in expectation block ({type(e).__name__}), fail closed"
        if not denied:
            sys.exit(0)
        _log(agent, payload.get("tool_name"), payload.get("tool_input"), "deny", reason)
        sys.stderr.write(
            f"EXPECTATION BLOCK: the {agent} role may not read expectation files ({reason}). "
            "Do not try another route; report that you were blocked.\n")
        sys.exit(2)
    if agent != EXPECTATION:
        sys.exit(0)  # other roles: no output, no effect

    tool = payload.get("tool_name")
    tin = payload.get("tool_input")
    try:
        allowed, reason = decide(payload)
    except BaseException as e:  # any crash inside the gate denies
        allowed, reason = False, f"internal error in gate ({type(e).__name__}), fail closed"
    _log(agent, tool, tin, "allow" if allowed else "deny", reason)
    if allowed:
        sys.exit(0)
    _deny(reason)


if __name__ == "__main__":
    main()

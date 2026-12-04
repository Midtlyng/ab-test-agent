"""Unit tests for the expectation hook (src/my_analysis/expectation_gate.py).

Runs the hook as Claude Code does: JSON on stdin, exit code 2 = denied, 0 = allowed.
No model call, no data file.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROJ = ROOT
HOOK = ROOT / "src" / "my_analysis" / "expectation_gate.py"


@pytest.fixture(autouse=True)
def project(tmp_path, monkeypatch):
    """Run the hook against a temporary project folder, so its log never touches docs/gate_test/."""
    global PROJ
    PROJ = tmp_path
    yield


def run(agent, tool, tool_input):
    payload = {"session_id": "unit", "hook_event_name": "PreToolUse", "cwd": str(PROJ),
               "tool_name": tool, "tool_input": tool_input}
    if agent is not None:
        payload["agent_type"] = agent
    p = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True,
                       text=True, env={"CLAUDE_PROJECT_DIR": str(PROJ), "PATH": "/usr/bin:/bin"})
    return p.returncode, p.stderr


@pytest.mark.parametrize("agent,tool,tin", [
    ("analyst", "Read", {"file_path": "runs/x/expectation.md"}),
    ("auditor", "Read", {"file_path": "expectation.md"}),
    ("analyst", "Bash", {"command": "cat runs/x/expectation.md"}),
    ("analyst", "Read", {"file_path": "/abs/elsewhere/runs/x/expectation.md"}),
    ("auditor", "Grep", {"pattern": "sign", "path": "runs/x/expectation.md"}),
    ("analyst", "Glob", {"pattern": "**/expectation.md"}),
    ("analyst", "Grep", {"pattern": "x", "glob": "expectation.md"}),
])
def test_expectation_denied_for_analyst_and_auditor(agent, tool, tin):
    rc, err = run(agent, tool, tin)
    assert rc == 2
    assert "EXPECTATION BLOCK" in err


@pytest.mark.parametrize("agent,tool,tin", [
    ("analyst", "Read", {"file_path": "runs/x/design.json"}),
    ("auditor", "Read", {"file_path": "runs/x/report.md"}),
    ("analyst", "Bash", {"command": "uv run python runs/x/src/01_read.py"}),
    ("analyst", "Read", {"file_path": "runs/x/expectation_notes.txt"}),
    (None, "Read", {"file_path": "runs/x/expectation.md"}),   # Orchestrator (main session)
    ("general-purpose", "Read", {"file_path": "expectation.md"}),
])
def test_other_calls_allowed(agent, tool, tin):
    rc, err = run(agent, tool, tin)
    assert rc == 0 and err == ""


def test_expectation_role_rules_unchanged():
    assert run("expectation", "Read", {"file_path": "plan.md"})[0] == 0
    assert run("expectation", "Write", {"file_path": "expectation.md"})[0] == 0
    assert run("expectation", "Read", {"file_path": "results/x"})[0] == 2

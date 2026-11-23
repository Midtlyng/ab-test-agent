"""The verdict rule. Code, not an LLM judgement (plan.md section 8).

VERIFIED only if all applicable checks pass. 'Not applicable' counts as pass.
Warnings are shown and do not fail. Otherwise NOT VERIFIED, naming the failed
checks. The rule does not change after results are seen.
"""
from __future__ import annotations

VERIFIED = "VERIFIED"
NOT_VERIFIED = "NOT VERIFIED"


def compute_verdict(checks: dict[str, dict]) -> dict:
    failed = [n for n, r in checks.items() if r["status"] == "fail"]
    warnings = [n for n, r in checks.items() if r.get("warn") and r["status"] != "fail"]
    counts = {s: sum(1 for r in checks.values() if r["status"] == s) for s in ("pass", "fail", "na")}
    return dict(verdict=NOT_VERIFIED if failed else VERIFIED, failed=failed,
                warnings=warnings, counts=counts)

"""Validate the conservative publication gate for the six-claim audit."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
verdict = json.loads((OUT / "verdict.json").read_text(encoding="utf-8"))
claims = verdict["claims"]
expected = {
    "c1_definition",
    "c2_axiomatic",
    "c3_limits",
    "c4_high_dim_discrimination",
    "c5_maggn_speedup",
    "c6_outlier_bound",
}
errors: list[str] = []
if set(claims) != expected:
    errors.append("claim keys do not match the six-claim ledger")
if any(item.get("paper_claim_verified") is not False for item in claims.values()):
    errors.append("paper_claim_verified must remain false for every claim")
finite_passed = sum(bool(item["finite_proxy_passed"]) for item in claims.values())
summary = verdict["summary"]
if summary["finite_proxies_passed"] != finite_passed:
    errors.append("finite-proxy summary count is inconsistent")
if summary["finite_proxies_total"] != len(expected):
    errors.append("finite-proxy total is inconsistent")
if summary["paper_claims_verified"] != 0 or summary["overall"] != "INCONCLUSIVE":
    errors.append("overall status must remain conservative")

gate = {
    "schema_version": 1,
    "paper": verdict["paper"],
    "gate_date": date.today().isoformat(),
    "tests_passed": finite_passed == len(expected),
    "publication_gate_passed": not errors,
    "full_paper_reproduction": False,
    "finite_proxies_passed": finite_passed,
    "finite_proxies_total": len(expected),
    "paper_claims_verified": 0,
    "paper_claims_total": len(expected),
    "overall": "INCONCLUSIVE",
    "errors": errors,
    "notes": [
        "PASS means the evidence package is internally consistent and honestly scoped.",
        "PASS does not mean the paper has been fully reproduced.",
    ],
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "gate.json").write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")
(ROOT / "publication_gate.json").write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")
if errors:
    raise SystemExit("Publication gate: FAIL\n- " + "\n- ".join(errors))
print(
    f"Publication gate: PASS; finite proxies {finite_passed}/{len(expected)}; "
    "paper claims 0/6; overall INCONCLUSIVE"
)


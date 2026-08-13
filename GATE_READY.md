# Publication gate — Magnitude Distance

**Package status:** ready for publication as a conservative finite-proxy evidence audit

- Finite numerical proxies: **4/6 pass**
- Paper-level claims independently verified: **0/6**
- Overall reproduction status: **INCONCLUSIVE**
- `publication_gate_passed`: **true**
- Full paper reproduction: **false**
- `tests_passed`: **false** because C4 fails and C5 is deferred

A gate `PASS` means the claim ledger, generated measurements, and limitations are internally consistent. It does not mean that the paper's theorems or experiments have been reproduced.

Authoritative records:

- [outputs/verdict.json](outputs/verdict.json)
- [publication_gate.json](publication_gate.json)

Re-run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 repro/src/verify.py
PYTHONDONTWRITEBYTECODE=1 python3 repro/src/finalize_gate.py
```

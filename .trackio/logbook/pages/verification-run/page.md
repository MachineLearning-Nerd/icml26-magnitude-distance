# Verification run

Run from the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 repro/src/verify.py
PYTHONDONTWRITEBYTECODE=1 python3 repro/src/finalize_gate.py
```

Observed on 2026-08-13:

```text
Finite proxies: 4/6; paper claims: 0/6; overall: INCONCLUSIVE
Publication gate: PASS; finite proxies 4/6; paper claims 0/6; overall INCONCLUSIVE
```

The gate pass means the generated records are internally consistent. It does
not mean all tests pass or that the paper is reproduced.

# Claim ledger

The machine-readable source of truth is
`outputs/verdict.json`. Every claim has `paper_claim_verified: false`.

| Claim | Paper reference | Status | Evidence file |
| --- | --- | --- | --- |
| C1 Definition | Definition 4.2 | `FINITE_DEFINITION_PROXY` — pass | `outputs/core_claims.json` |
| C2 Axioms and no triangle inequality | Theorem 5.2 | `FINITE_AXIOMATIC_PROXY` — pass | `outputs/core_claims.json`, `outputs/triangle_counterexample.json` |
| C3 Limits | Theorem 5.3 | `FINITE_LIMIT_PROXY` — pass | `outputs/core_claims.json` |
| C4 High-dimensional discrimination | Section 5.3, Figure 2 | `FINITE_HIGH_DIM_DISCRIMINATION_PROXY` — fail | `outputs/highdim_outlier_claims.json` |
| C5 MagGN speedup | Sections 6–7, Table 1 | `DEFERRED_GPU_EXPERIMENT` | no local run |
| C6 Outlier robustness | Theorem 5.5, Section 5.4 | `FINITE_OUTLIER_BOUND_PROXY` — pass | `outputs/highdim_outlier_claims.json` |

Passing a finite proxy means only that the selected deterministic computation
passed its local criterion. It is not theorem-level verification.

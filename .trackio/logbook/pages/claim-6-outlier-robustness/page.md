# C6 — Outlier-bound proxy

**Paper reference:** Theorem 5.5 and Section 5.4

The finite probe checks the bound
`0 <= d_Mag <= 2 |X union Y|` over 200 random cases and moves 10% of a
five-dimensional sample through radii 2 to 1000.

- Maximum observed bound ratio: **0.495**
- Bound check: **pass**
- Magnitude curve plateaus near **50**
- Exact POT transport comparison: **deferred**; POT is unavailable
- Coordinate-wise fallback is recorded but not used to assert unbounded
  optimal transport

Status: **FINITE_OUTLIER_BOUND_PROXY — pass**. This is a finite numerical
bound/saturation check, not theorem proof.

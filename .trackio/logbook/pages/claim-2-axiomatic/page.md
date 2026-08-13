# C2 — Axiomatic proxy

**Paper reference:** Theorem 5.2

The finite probe checks symmetry on 50 pairs, non-negativity on 400 pairs,
self-distance, and explicitly searches for the paper's stated
triangle-inequality failure in dimension 2.

- Symmetry maximum difference: **6.20e-7**, using a recorded **1e-5** finite tolerance
- Minimum observed non-negative distance: **1.79e-4**
- Self-distance absolute value: **1.02e-9**
- Triangle counterexample: violation **3.58e-4** at dimension 2

Status: **FINITE_AXIOMATIC_PROXY — pass**. The counterexample is a negative
control; the finite checks are not a proof of the theorem or the complete
magnitude-equivalence characterization.

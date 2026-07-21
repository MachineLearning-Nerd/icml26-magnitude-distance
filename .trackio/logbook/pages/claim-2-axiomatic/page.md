# Claim 2 — Axiomatic


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_12032a1aeb1b", "created_at": "2026-07-21T15:50:27+00:00", "title": "C2: Thm 5.2 axiomatic properties — VERIFIED"}
-->
Magnitude distance is **symmetric, non-negative, identity-of-indiscernibles (up to magnitude equivalence), and violates the triangle inequality in R^D for D>1**.

**VERIFIED, with an explicit negative control.**
- Symmetry: max-abs-diff **7.1e-15**
- Non-negativity: **0** negative instances observed (min 1.8e-4)
- Identity: self-distance **≈0** (−1e-9)
- **Triangle inequality VIOLATED** — counterexample found: dim 2, `d(A,B)=0.032`, `d(B,C)=0.250`, `d(A,C)=0.282` → violation **3.6e-4** at t=0.239. (This is the key differentiator from a metric.)

Evidence: `outputs/core_claims.json → C2_axiomatic_properties`, `outputs/triangle_counterexample.json`.

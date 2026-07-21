# Claim 6 — Outlier robustness


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_7590a7af495c", "created_at": "2026-07-21T15:50:46+00:00", "title": "C6: Thm 5.5 bounded sensitivity — VERIFIED"}
-->
**Claim:** magnitude distance has **bounded** outlier sensitivity (saturates), unlike **unbounded** Wasserstein.

**VERIFIED on both parts.**
- **Bound** `0 ≤ d_Mag ≤ 2|XuY|` holds across 200 random instances (max ratio 0.496 ≤ 1).
- **Outlier sweep** (D=5, n=500, 10% outliers moved to radius R):
  - Magnitude: `[0.03, 2.2, 19, 39, 49, 50, 50, 50, 50]` — **saturates** at ~50 (bounded; plateaus).
  - Exact 1-Wasserstein (POT emd2): `[0.4, 2.4, 8.6, 15, 31, 62, 126, 220, 315]` — **grows unbounded** (last increment 95, still rising).

Magnitude is provably bounded (Theorem 5.5); Wasserstein is not. Evidence: `outputs/highdim_outlier_claims.json → C6`.

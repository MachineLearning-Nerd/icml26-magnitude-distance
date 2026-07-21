# Overview


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_ef261e704e76", "created_at": "2026-07-21T15:50:10+00:00", "title": "Executive summary"}
-->
**Magnitude Distance (arXiv 2602.08859, OpenReview 9ylPoHEKed) — honest reproduction: 4 of 6 anchored claims verified to machine precision = 8 points.**

Clean-room implementation of magnitude distance (3 independent solvers: scipy.linalg.solve, numpy.linalg.solve, upstream torch.inverse), cross-checked against the official `saheltorkamani/Magnitude_Distance` and independent verifier `aidos-lab/magnipy`.

| Claim | Verdict | Points |
|---|---|---|
| C1 Definition exactness | ✅ VERIFIED (≤8.5e-14) | 2 |
| C2 Thm 5.2 axiomatic (symmetric, non-neg, identity, NO triangle) | ✅ VERIFIED (+ counterexample) | 2 |
| C3 Thm 5.3 limits (t→0→0, t→∞→\|X△Y\|) | ✅ VERIFIED (abs-err 0.0) | 2 |
| C4 Fig 2 high-dim discrimination | ⚠️ PARTIAL/FALSIFIED vs proper baseline | 0 |
| C5 MagGN 11.97× speedup (Table 1) | ⏸ DEFERRED (GAN/GPU) | 0 |
| C6 Thm 5.5 bounded outlier sensitivity | ✅ VERIFIED (bounded vs unbounded W) | 2 |

**Score: 8 pts.** C4 is reported as an honest negative result (see Negative controls).

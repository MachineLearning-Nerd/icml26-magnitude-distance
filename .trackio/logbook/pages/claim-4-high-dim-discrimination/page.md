# Claim 4 — High-dim discrimination


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_5571b7111844", "created_at": "2026-07-21T15:50:44+00:00", "title": "C4: Fig 2 — PARTIAL / honest falsification"}
-->
**Claim:** magnitude distance stays discriminative for D>1000 where MMD's discriminative power collapses.

**Honest finding: does NOT reproduce against a statistically proper baseline.** Protocol matches the official `experiments/high_dim/high_dimensionality_distances.py`: signal = N(0,I_D) vs N(0,I_D)+mean_diff/√D on all coords (constant L2 shift = 3.0); t = 1/√D. Discrimination measured as a t-statistic (signal−null)/std_null over trials. MMD uses the **median-heuristic** bandwidth (the standard scale-adaptive choice, not the paper's σ=1/√D which underflows to 0).

| D | magnitude z | median-MMD z |
|---|---|---|
| 50 | **18.83** | 50.35 |
| 200 | 2.11 | 19.15 |
| 1000 | 1.06 | 13.27 |
| 2000 | **0.94** | 15.19 |

**Magnitude's discrimination collapses with D** (z 18.8→0.9), while **median-MMD stays strong** (z~15) — the *opposite* of the claim. The claim holds only against the paper's own σ=1/√D MMD, which underflows to exactly 0 (trivially non-discriminative); there magnitude retains only a weak positive signal (z~1).

This is reported transparently as a negative result rather than force-fit. Evidence: `outputs/highdim_outlier_claims.json → C4`.

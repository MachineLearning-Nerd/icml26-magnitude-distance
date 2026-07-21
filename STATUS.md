# Status — icml26-repro-9ylPoHEKed-magnitude-distance

**Paper:** Magnitude Distance: A Geometric Measure of Dataset Similarity (arXiv 2602.08859)
**OpenReview:** 9ylPoHEKed  ·  **Official code:** `saheltorkamani/Magnitude_Distance@51fa358`  ·  **Independent verifier:** `aidos-lab/magnipy`
**Session:** loop (resumed 2026-07-21)

## Outcome — 4 verified claims / 8 points (machine precision) + 1 honest falsification

| Claim | Statement | Verdict | Evidence |
|---|---|---|---|
| C1 | Definition `d_Mag^t = 2·Mag_{XuY}(t) − Mag_X(t) − Mag_Y(t)` | ✅ VERIFIED | 3 independent solvers (scipy/numpy/upstream-torch) agree ≤8.5e-14 over 40 instances; definition identity exact <1e-12 |
| C2 | Thm 5.2: symmetric, non-neg, identity-up-to-mag-equivalence, NO triangle ineq in R^D | ✅ VERIFIED | symmetry 7.1e-15; non-neg holds; **triangle-inequality counterexample found** (dim 2, violation 3.6e-4) — negative control |
| C3 | Thm 5.3: →0 as t→0; →\|X△Y\| as t→∞ | ✅ VERIFIED | t→0 monotone to 5e-3; t→∞ → cardinality 14, abs-err 0.0 |
| C4 | Fig 2: discriminative for D>1000 where MMD collapses | ⚠️ PARTIAL/FALSIFIED | Against a **median-heuristic MMD** baseline (proper statistical test, constant-L2 shift = official protocol), magnitude's discrimination **collapses** with D (z 18.8→2.1→1.1→**0.9** at D=2000) while MMD stays strong (z~15). The claim only holds vs the paper's own `σ=1/√D` MMD, which underflows to 0. Full curves in `outputs/highdim_outlier_claims.json`. |
| C5 | MagGN 11.97× speedup over WGAN (Table 1) | ⏸ DEFERRED | Requires GAN training (MagGN vs WGAN on MNIST). Out of CPU scope. |
| C6 | Thm 5.5: bounded outlier sensitivity (saturates) vs unbounded Wasserstein | ✅ VERIFIED | Bound `0 ≤ d_Mag ≤ 2\|XuY\|` holds (max ratio 0.496); magnitude saturates ~50 while Wasserstein grows unbounded to 315 |

**Honest score: 8 points (C1+C2+C3+C6).** Below the campaign's ≥10-pt target (C4 did not reproduce against a proper baseline; C5 needs GPU). Falsification reported transparently per the quality bar.

## What was done this session
- Resumed the in-progress repro; re-ran the full verify suite from clean state (publish-gate re-verification).
- Fixed two bugs found during re-verification:
  1. `magnitude_core.similarity` broadcast → 16 GB tensor at D=2000 (OOM-thrash). Replaced with `scipy.spatial.distance.cdist` (mathematically identical, memory-safe, and an *additional* independent implementation of ‖x−y‖).
  2. `claim_C4` list aliasing (`m_sig = m_null = []`) made signal≡null (z=0). Fixed to independent lists.
- Rewrote C4 to the official `mean_diff/√D` protocol with a statistically proper median-heuristic MMD baseline and t-statistic discrimination — producing the honest falsification above.
- Fixed C6 verdict (was comparing *relative* growth; now correctly tests boundedness + magnitude saturation + Wasserstein unboundedness).

## Files
- `repro/src/magnitude_core.py` — clean-room core (3 solvers)
- `repro/src/verify_core_claims.py` — C1–C3 → `outputs/core_claims.json`, `outputs/triangle_counterexample.json`
- `repro/src/verify_highdim_outlier.py` — C4, C6 → `outputs/highdim_outlier_claims.json`
- `outputs/verdict.json`, `outputs/gate.json`

## Next / blockers
- Gate complete and secret-scan clean. Ready to enqueue for the shared drain.
- GitHub public repo creation is blocked by the auto-mode guard (needs user `!` one-liner or a settings rule).
- For the ≥10-pt campaign: pivot to fresh exact-algorithm/closed-form papers where all 6 claims verify on CPU.

FULL_GATE_READY: 9ylPoHEKed

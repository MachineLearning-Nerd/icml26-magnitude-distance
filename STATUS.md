# Status — Magnitude Distance

**Paper:** [Magnitude Distance: A Geometric Measure of Dataset Similarity](https://arxiv.org/abs/2602.08859)
**OpenReview:** `9ylPoHEKed`
**Authors:** Sahel Torkamani, Henry Gouk, and Rik Sarkar

## Current result

- 4/6 finite proxies pass.
- 0/6 paper-level claims are independently verified.
- Overall status: **INCONCLUSIVE**.
- C4 fails the selected median-heuristic MMD comparison: magnitude z-score is 0.94 at D=2000 while median-MMD is 15.19.
- C5 is deferred because the MNIST MagGN/WGAN training and timing experiment is absent.
- C6 passes the finite bound-and-saturation proxy; exact POT transport comparison is deferred.

The former status said “4/6 claims verified” and treated historical Torch/POT measurements as rerunnable. The current package distinguishes bundled finite computations, missing dependencies, negative results, and paper-level verification.

## Claim statuses

| Claim | Status | Evidence |
| --- | --- | --- |
| C1 definition | `FINITE_DEFINITION_PROXY` — pass | Cholesky/direct NumPy agreement max error 3.55e-15 across 40 cases; definition identity error 0.0. |
| C2 axiomatic properties | `FINITE_AXIOMATIC_PROXY` — pass | Symmetry max difference 6.20e-7 under a 1e-5 finite tolerance; no sampled negative values; dimension-2 triangle counterexample with violation 3.58e-4. |
| C3 scale limits | `FINITE_LIMIT_PROXY` — pass | Small-scale value reaches 5.43e-3; large-scale target 14 has error 2.38e-5. |
| C4 high-dimensional discrimination | `FINITE_HIGH_DIM_DISCRIMINATION_PROXY` — fail | Magnitude z: 18.83, 2.11, 1.06, 0.94; median-MMD z: 50.35, 19.15, 13.27, 15.19. |
| C5 MagGN speedup | `DEFERRED_GPU_EXPERIMENT` | No matching MNIST GAN training or timing harness. |
| C6 outlier bound | `FINITE_OUTLIER_BOUND_PROXY` — pass | Bound ratio max 0.495; magnitude curve plateaus near 50. Exact transport comparison is not asserted without POT. |

Authoritative machine-readable records are [outputs/verdict.json](outputs/verdict.json) and [publication_gate.json](publication_gate.json).

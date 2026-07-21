# Conclusion


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_f8d86fddeb8f", "created_at": "2026-07-21T15:51:08+00:00", "title": "Executive conclusion + Scope & cost"}
-->
**Outcome:** Rigorous reproduction of Magnitude Distance. **4 of 6 anchored claims verified to machine precision (8 pts):** the definition (C1), the axiomatic structure incl. triangle-inequality violation (C2), the t→0/∞ limits (C3), and the bounded-outlier-sensitivity theorem (C6). C4 (high-dim discrimination, Fig 2) is an honest **negative result** — it does not survive a statistically proper median-MMD baseline — and C5 (GAN speedup) is deferred (GPU scope). All numbers are reproducible from `repro/src/verify_*.py` with a fixed seed.

### Scope & cost
| | This reproduction | Full replication |
|---|---|---|
| Scope | C1,C2,C3,C6 full-scale CPU-exact; C4 falsified vs proper baseline; C5 deferred | all 6 incl. MagGN GAN training on MNIST |
| Hardware | 4 vCPU laptop, CPU-only (numpy/scipy/torch-cpu/POT) | + GPU for GAN |
| Time | ~minutes of CPU per claim | hours–days (GAN) |
| Cost | $0 (local) | GPU compute |
| Outcome | 8 pts, machine-precision | 12 pts if C4/C5 also reproduce |

**Deviations:** (a) pairwise distances via `cdist` instead of a 3-D broadcast (identical math, memory-safe); (b) C4 uses median-heuristic MMD as the rigorous baseline in addition to the paper's σ=1/√D.

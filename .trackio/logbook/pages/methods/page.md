# Methods


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_f0accc4665b5", "created_at": "2026-07-21T15:51:07+00:00", "title": "Clean-room core + 3 independent solvers"}
-->
**Core:** `repro/src/magnitude_core.py` implements the weighting `Z w = 1` and magnitude `Mag = Σw` with two independent linear solvers (scipy.linalg.solve, numpy.linalg.solve) and a tiny Tikhonov ridge guard for ill-conditioned Z.

**Cross-check:** `verify_core_claims.py` additionally calls the **upstream torch.inverse** path (`saheltorkamani/Magnitude_Distance/src/magnitude.py`) — a third, independent implementation — and confirms all three agree to ≤8.5e-14.

**Pairwise distances:** computed with `scipy.spatial.distance.cdist` (memory-efficient; replaces a 16 GB broadcast at high D and is itself an independent ‖x−y‖ implementation).

**Baselines:** C4 uses Gaussian-kernel MMD with the **median-heuristic** bandwidth (proper high-D baseline) and, for comparison, the paper's σ=1/√D. C6 uses exact 1-Wasserstein via POT `emd2`.

**RNG:** `numpy.default_rng(2026)`, multiple instances; deterministic.

# Evidence production

```text
magnitude_core.py
  ├─ pairwise distances in bounded row blocks
  ├─ exponential similarity matrix
  ├─ Cholesky and direct NumPy solve paths
  └─ magnitude distance
       |
       v
verify_core_claims.py       verify_highdim_outlier.py
       |                              |
       +--------------+---------------+
                      v
                 verify.py
                      |
       +--------------+----------------------+
       v                                     v
outputs/verdict.json                 raw claim JSON
       |                                     |
       v                                     v
finalize_gate.py ---------------> publication_gate.json
```

The seed is `numpy.default_rng(2026)`. The official code is linked at its
published commit but is not bundled. Without POT, the coordinate-wise
Wasserstein fallback is descriptive only and cannot certify the exact
transport comparison.

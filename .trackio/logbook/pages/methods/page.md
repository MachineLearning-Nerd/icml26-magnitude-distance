# Methods and scope

- Seed: `numpy.default_rng(2026)`
- Core: blocked pairwise Euclidean distances, exponential similarity, and
  finite linear solves
- Local solver paths: Cholesky and direct `numpy.linalg.solve`
- C1–C3: finite algebraic probes
- C4: six trials at each of four dimensions with a median-heuristic MMD
  comparison
- C6: 200 bound checks plus a deterministic outlier-radius sweep
- C5: no training run
- Official code: referenced at commit `51fa3580...`, not copied into this
  repository
- Exact POT transport: unavailable in the current environment

The verifier intentionally emits conservative statuses and keeps all
paper-level verification flags false.

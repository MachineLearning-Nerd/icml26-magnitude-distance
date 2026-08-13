# ICML 2026 — Magnitude Distance

Independent finite-proxy evidence audit for **Magnitude Distance: A Geometric Measure of Dataset Similarity** by Sahel Torkamani, Henry Gouk, and Rik Sarkar.

This is the normalized repository for the former `icml26-repro-9ylPoHEKed-magnitude-distance`. The canonical repository is `MachineLearning-Nerd/icml26-magnitude-distance`, with one canonical branch: `main`.

## Result

**Overall status: INCONCLUSIVE**

- 4/6 finite numerical proxies pass.
- 0/6 paper-level claims are independently verified.
- C4 does not reproduce the paper's high-dimensional advantage against the median-heuristic MMD baseline: magnitude z-score falls from 18.83 to 0.94 while median-MMD remains 15.19 at D=2000.
- C5 is deferred because the MNIST MagGN/WGAN training and timing experiment is not bundled.
- C6 passes a finite bound-and-saturation proxy, but its exact transport comparison is deferred because POT is not installed in the rerunnable environment.

A finite proxy passing is evidence about the selected computation only. It is not a proof, complete replication, or official implementation.

## Paper

The paper defines a dataset dissimilarity from the magnitude of a finite point set under the exponential similarity
`zeta_t(x,y) = exp(-t ||x-y||_2)`. It studies the definition and axiomatic behavior, scale limits, high-dimensional discrimination, a MagGN generative objective, and robustness to outliers.

- Authors: Sahel Torkamani, Henry Gouk, and Rik Sarkar
- arXiv: [2602.08859](https://arxiv.org/abs/2602.08859)
- HTML paper: [arxiv.org/html/2602.08859](https://arxiv.org/html/2602.08859)
- OpenReview: [9ylPoHEKed](https://openreview.net/forum?id=9ylPoHEKed)
- Official code snapshot: [saheltorkamani/Magnitude_Distance@51fa358](https://github.com/saheltorkamani/Magnitude_Distance/tree/51fa3580f12a25d327e64569ab9a6055b174d0ef)
- Independent verifier referenced by the audit: [aidos-lab/magnipy](https://github.com/aidos-lab/magnipy)
- Local paper snapshot: [docs/paper.html](docs/paper.html)

## Repository contents

| Path | Role |
| --- | --- |
| `repro/src/magnitude_core.py` | Clean-room magnitude and distance implementation with blocked pairwise distances, Cholesky, and direct NumPy solve paths. |
| `repro/src/verify.py` | Canonical six-claim audit and normalized claim ledger. |
| `repro/src/verify_core_claims.py` | C1–C3 finite definition, axiomatic, and limit probes. |
| `repro/src/verify_highdim_outlier.py` | C4 high-dimensional probe and C6 bound/outlier probe. |
| `repro/src/finalize_gate.py` | Checks the ledger invariants and writes the publication gate. |
| `outputs/verdict.json` | Authoritative claim statuses, measurements, and limitations. |
| `outputs/core_claims.json` | Raw C1–C3 measurements. |
| `outputs/highdim_outlier_claims.json` | Raw C4/C6 measurements. |
| `outputs/triangle_counterexample.json` | C2 negative-control counterexample. |
| `publication_gate.json` | Generated package-consistency gate. |
| `.trackio/` | Claim-by-claim evidence production logbook. |

The official implementation is linked for provenance but is not copied into this repository. The local audit is intentionally independent and rerunnable without PyTorch, POT, or the authors' training environment.

## Claim-to-evidence ledger

| Claim | Paper reference | How evidence is produced | Status |
| --- | --- | --- | --- |
| C1 — Definition | Definition 4.2 | 40 deterministic random finite sets; compare Cholesky and direct NumPy solutions, then compare the direct definition with `2 Mag(X union Y) - Mag(X) - Mag(Y)`. | `FINITE_DEFINITION_PROXY` — pass |
| C2 — Axioms and no triangle inequality | Theorem 5.2 | 50 symmetry checks, 400 non-negativity checks, a self-distance check, and a dimension-2 triangle-inequality negative control. | `FINITE_AXIOMATIC_PROXY` — pass |
| C3 — Scale limits | Theorem 5.3 | Evaluate one fixed disjoint pair over small and large scale grids; compare the large-scale value with symmetric-difference cardinality. | `FINITE_LIMIT_PROXY` — pass |
| C4 — High-dimensional discrimination | Section 5.3, Figure 2 | Use the constant-L2 mean-shift protocol at D = 50, 200, 1000, 2000 and compare magnitude with median-heuristic Gaussian MMD. | `FINITE_HIGH_DIM_DISCRIMINATION_PROXY` — fail |
| C5 — MagGN speedup | Sections 6–7, Table 1 | No local GAN training, checkpoints, matching hardware, or timing harness is present. | `DEFERRED_GPU_EXPERIMENT` |
| C6 — Outlier robustness | Theorem 5.5, Section 5.4 | Check `0 <= d_Mag <= 2|X union Y|` over 200 finite cases and run the magnitude outlier sweep. Exact POT transport comparison is deferred. | `FINITE_OUTLIER_BOUND_PROXY` — pass |

Every claim has `paper_claim_verified: false` in [outputs/verdict.json](outputs/verdict.json).

## Evidence production path

```text
repro/src/magnitude_core.py
        |
        v
verify_core_claims.py + verify_highdim_outlier.py
        |
        v
repro/src/verify.py
        |
        +--> outputs/core_claims.json
        +--> outputs/highdim_outlier_claims.json
        +--> outputs/verdict.json
        |
        v
repro/src/finalize_gate.py
        |
        +--> outputs/gate.json
        +--> publication_gate.json
```

Run from the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 repro/src/verify.py
PYTHONDONTWRITEBYTECODE=1 python3 repro/src/finalize_gate.py
python3 -m json.tool outputs/verdict.json
python3 -m json.tool publication_gate.json
```

Expected summary:

```text
Finite proxies: 4/6; paper claims: 0/6; overall: INCONCLUSIVE
Publication gate: PASS; finite proxies 4/6; paper claims 0/6; overall INCONCLUSIVE
```

The gate `PASS` means the package is internally consistent and honestly scoped. It does not mean the paper has been fully reproduced.

## Branch policy

The historical repository had one public branch, `master`, and one legacy audit commit. The normalized repository has one public branch, `main`. There are no claim-specific branches: all claim evidence is recorded in the canonical ledger and logbook. See [BRANCH_AUDIT.md](BRANCH_AUDIT.md).

## Citation

```bibtex
@inproceedings{torkamani2026magnitude,
  title={Magnitude Distance: A Geometric Measure of Dataset Similarity},
  author={Torkamani, Sahel and Gouk, Henry and Sarkar, Rik},
  booktitle={Forty-third International Conference on Machine Learning},
  year={2026},
  url={https://openreview.net/forum?id=9ylPoHEKed}
}
```

## Thank you

Thank you to Sahel Torkamani, Henry Gouk, and Rik Sarkar for developing and sharing this geometric approach to comparing finite datasets, together with the theory and experiments that motivated this audit. This repository is an independent educational evidence audit, not an official implementation, endorsement, or claim of authorship by the paper authors.

## Attribution

The repository-level audit code and documentation are maintained by MachineLearning-Nerd. The paper, its text, figures, terminology, and scientific claims remain the authors' work. Consult the upstream repository and paper for their applicable licenses.

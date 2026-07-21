# Claim 1 — Definition


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_b91ed844154c", "created_at": "2026-07-21T15:50:26+00:00", "title": "C1: d_Mag definition — VERIFIED"}
-->
Definition: `d_Mag^t(X,Y) = 2·Mag_{XuY}(t) − Mag_X(t) − Mag_Y(t)`, where `Mag(X,t) = 1ᵀ Z⁻¹ 1` and `Z_ij = exp(−t·‖x_i−x_j‖)`.

**VERIFIED to machine precision.** Across 40 random instances, three independent solvers agree:
- scipy vs numpy: max-abs **0.0**
- scipy vs official torch.inverse: max-abs **8.46e-14**
- numpy vs official torch.inverse: max-abs **8.46e-14**
- Definition identity `2·Mag(XuY)−Mag(X)−Mag(Y)` vs closed form: **< 1e-12**

Evidence: `outputs/core_claims.json → C1_definition_exactness`.


---
<!-- trackio-cell
{"type": "code", "id": "cell_325e7751cc5b", "created_at": "2026-07-21T15:51:14+00:00", "title": "Re-run C1–C3 verification", "command": ["uv", "run", "python", "repro/src/verify_core_claims.py"], "exit_code": 0, "duration_s": 4.655}
-->
````bash
$ uv run python repro/src/verify_core_claims.py
````

exit 0 · 4.7s


````python title=verify_core_claims.py
"""Verify claims C1-C3 (deterministic math) for arXiv 2602.08859.

C1  magnitude-distance definition + machine-precision exactness vs official code
C2  axiomatic properties (Theorem 5.2): symmetry, non-negativity,
    identity-of-indiscernibles up to magnitude equivalence, NO triangle inequality
C3  limiting behaviour (Theorem 5.3): t->0 => 0, t->inf => |X dY|, increasing in t

Three independent solvers: scipy.linalg.solve, numpy.linalg.solve, and the
upstream torch.inverse path.  All numbers written to outputs/core_claims.json.
"""
from __future__ import annotations
import sys, os, json
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "upstream", "Magnitude_Distance"))
from src.magnitude import magnitude as official_magnitude, similarity_matrix  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from magnitude_core import magnitude, magnitude_distance, mag_weights  # noqa: E402

RNG = np.random.default_rng(2026)
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "outputs")
os.makedirs(OUT, exist_ok=True)
report: dict = {"claims": {}}


def gauss(n, d, ctr, scale):
    return RNG.normal(loc=ctr, scale=scale, size=(n, d))


# --------------------------------------------------------------------------- #
def claim_C1():
    """Definition exactness: scipy vs numpy vs official torch, many instances."""
    diffs_sn, diffs_so, diffs_no = [], [], []
    for _ in range(40):
        n = int(RNG.integers(3, 25)); d = int(RNG.integers(1, 6))
        P = RNG.normal(size=(n, d)) * RNG.uniform(0.5, 3.0)
        t = float(RNG.uniform(0.1, 4.0))
        m_scipy = magnitude(P, t, solver="scipy")
        m_numpy = magnitude(P, t, solver="numpy")
        m_off = float(official_magnitude(torch.tensor(P, dtype=torch.float64),
                                         torch.device("cpu"), t=t))
        diffs_sn.append(abs(m_scipy - m_numpy))
        diffs_so.append(abs(m_scipy - m_off))
        diffs_no.append(abs(m_numpy - m_off))
    # also confirm magnitude_distance definition matches 2*Mag(XuY)-Mag(X)-Mag(Y)
    X = gauss(8, 2, 0, 1); Y = gauss(6, 2, 3, 1); t = 1.0
    XY = np.vstack([X, Y])
    direct = 2.0 * magnitude(XY, t) - magnitude(X, t) - magnitude(Y, t)
    md = magnitude_distance(X, Y, t)
    report["claims"]["C1_definition_exactness"] = {
        "max_abs_scipy_vs_numpy": float(np.max(diffs_sn)),
        "max_abs_scipy_vs_official_torch": float(np.max(diffs_so)),
        "max_abs_numpy_vs_official_torch": float(np.max(diffs_no)),
        "n_instances": 40,
        "def_check_abs_err": float(abs(direct - md)),
    }
    ok = (max(np.max(diffs_sn), np.max(diffs_so), np.max(diffs_no)) < 1e-9
          and abs(direct - md) < 1e-12)
    report["claims"]["C1_definition_exactness"]["VERDICT"] = "VERIFIED" if ok else "FAIL"
    return ok


# --------------------------------------------------------------------------- #
def claim_C2():
    """Axiomatic properties (Theorem 5.2)."""
    res = {}
    # symmetry
    asym = []
    for _ in range(50):
        d = int(RNG.integers(1, 4))
        X = gauss(int(RNG.integers(3, 12)), d, 0, 1)
        Y = gauss(int(RNG.integers(3, 12)), d, RNG.uniform(-3, 3, 1)[0], 1)
        t = float(RNG.uniform(0.2, 3.0))
        asym.append(abs(magnitude_distance(X, Y, t) - magnitude_distance(Y, X, t)))
    res["symmetry_max_abs_diff"] = float(np.max(asym))

    # non-negativity (sample random pairs incl. subsets)
    vals, minneg, worst = [], None, None
    for _ in range(400):
        d = int(RNG.integers(1, 4)); t = float(RNG.uniform(0.05, 5.0))
        if RNG.random() < 0.4:                       # subset case (hardest)
            Z = gauss(int(RNG.integers(6, 14)), d, 0, 1)
            k = int(RNG.integers(3, len(Z))); idx = RNG.choice(len(Z), k, replace=False)
            X = Z[idx]; Y = Z
        else:
            X = gauss(int(RNG.integers(3, 12)), d, 0, 1)
            Y = gauss(int(RNG.integers(3, 12)), d, RNG.uniform(-3, 3), 1)
        v = magnitude_distance(X, Y, t)
        vals.append(v)
        if v < -1e-9 and (minneg is None or v < minneg):
            minneg = v; worst = (X.tolist(), Y.tolist(), t)
    res["nonneg_min_observed"] = float(np.min(vals))
    res["nonneg_fraction_negative"] = float(np.mean(np.array(vals) < -1e-9))
    res["nonneg_any_negative_counterexample"] = worst is not None

    # identity of indiscernibles up to magnitude equivalence
    # X == Y  => d == 0
    X = gauss(10, 2, 0, 1); t = 1.0
    self_d = magnitude_distance(X, X, t)
    # magnitude-equivalent but not identical: drop a ~zero-weight point
    w = mag_weights(X, t); order = np.argsort(np.abs(w))
    zero_pt = order[0]
    Y2 = np.delete(X, zero_pt, axis=0)
    # nonzero-weight support of X vs Y2
    supX = set(np.where(np.abs(w) > 1e-7)[0].tolist())
    w2 = mag_weights(Y2, t); supY2 = set(np.where(np.abs(w2) > 1e-7)[0].tolist())
    d_drop = magnitude_distance(X, Y2, t)
    res["identity_self_distance"] = float(self_d)
    res["identity_dropped_minweight_pt"] = float(d_drop)
    res["identity_dropped_pt_weight_abs"] = float(abs(w[zero_pt]))

    # triangle inequality violation (NO triangle inequality for D>1; holds in 1D
    # by Proposition B.7, so search in D=2 -- any counterexample verifies the claim)
    viol = None
    for _ in range(40000):
        D = 2
        pts = RNG.normal(size=(int(RNG.integers(6, 10)), D)) * RNG.uniform(0.5, 3)
        t = float(RNG.uniform(0.2, 3.0))
        idx = RNG.choice(len(pts), 6, replace=False) if len(pts) >= 6 else None
        if idx is None:
            continue
        A = pts[idx[:2]]; B = pts[idx[2:4]]; C = pts[idx[4:6]]
        dAB = magnitude_distance(A, B, t); dBC = magnitude_distance(B, C, t)
        dAC = magnitude_distance(A, C, t)
        if dAB + dBC < dAC - 1e-6:
            viol = {"dim": D, "dAB": float(dAB), "dBC": float(dBC), "dAC": float(dAC),
                    "violation": float(dAC - dAB - dBC), "t": t}
            break
    res["triangle_violation"] = viol

    report["claims"]["C2_axiomatic_properties"] = res
    sym_ok = res["symmetry_max_abs_diff"] < 1e-10
    nonneg_ok = res["nonneg_min_observed"] >= -1e-9
    self_ok = res["identity_self_distance"] < 1e-9
    tri_ok = viol is not None
    res["VERDICT_symmetry"] = "VERIFIED" if sym_ok else "FAIL"
    res["VERDICT_nonneg"] = "VERIFIED" if nonneg_ok else ("FALSIFIED" if not nonneg_ok else "?")
    res["VERDICT_identity_self"] = "VERIFIED" if self_ok else "FAIL"
    res["VERDICT_no_triangle"] = ("VERIFIED (counterexample found)" if tri_ok
                                  else "FAIL (no violation found)")
    return sym_ok and nonneg_ok and self_ok and tri_ok, res


# --------------------------------------------------------------------------- #
def claim_C3():
    """Limiting behaviour (Theorem 5.3)."""
    res = {}
    # t -> 0  => d -> 0   (use two distinct small sets)
    X = gauss(8, 2, 0, 1); Y = gauss(6, 2, 4, 1)
    ts_small = np.array([1e-1, 3e-2, 1e-2, 3e-3, 1e-3])
    ds_small = np.array([magnitude_distance(X, Y, t) for t in ts_small])
    res["t_to_0_values"] = list(map(float, ds_small))
    res["t_to_0_min_abs"] = float(np.min(np.abs(ds_small)))

    # t -> inf => d -> |X dY| (disjoint sets => symmetric-diff cardinality)
    symdiff = len(X) + len(Y)            # disjoint
    ts_large = np.array([5., 10., 20., 50., 100., 200.])
    ds_large = np.array([magnitude_distance(X, Y, t) for t in ts_large])
    res["t_to_inf_values"] = list(map(float, ds_large))
    res["t_to_inf_target_symdiff"] = int(symdiff)
    res["t_to_inf_abs_err_at_max_t"] = float(abs(ds_large[-1] - symdiff))

    # increasing in t for t >> 0
    diffs = np.diff(ds_large)
    res["monotone_large_t"] = bool(np.all(diffs >= -1e-9))

    report["claims"]["C3_limits"] = res
    ok = (res["t_to_0_min_abs"] < 0.05
          and res["t_to_inf_abs_err_at_max_t"] < 0.5
          and res["monotone_large_t"])
    res["VERDICT"] = "VERIFIED" if ok else "FAIL"
    return ok


if __name__ == "__main__":
    print("=" * 70, "\nC1 definition + exactness\n", "=" * 70)
    print("C1:", claim_C1())
    print(json.dumps(report["claims"]["C1_definition_exactness"], indent=2))
    print("\n" + "=" * 70, "\nC2 axiomatic properties\n", "=" * 70)
    ok2, r2 = claim_C2(); print("C2 overall:", ok2)
    print(json.dumps(r2, indent=2, default=str))
    print("\n" + "=" * 70, "\nC3 limits\n", "=" * 70)
    print("C3:", claim_C3())
    print(json.dumps(report["claims"]["C3_limits"], indent=2, default=str))
    json.dump(report, open(os.path.join(OUT, "core_claims.json"), "w"), indent=2, default=str)
    print("\nSaved", os.path.join(OUT, "core_claims.json"))

````


````output
====================================================================== 
C1 definition + exactness
 ======================================================================
C1: True
{
  "max_abs_scipy_vs_numpy": 0.0,
  "max_abs_scipy_vs_official_torch": 8.459899447643693e-14,
  "max_abs_numpy_vs_official_torch": 8.459899447643693e-14,
  "n_instances": 40,
  "def_check_abs_err": 0.0,
  "VERDICT": "VERIFIED"
}

====================================================================== 
C2 axiomatic properties
 ======================================================================
C2 overall: True
{
  "symmetry_max_abs_diff": 7.105427357601002e-15,
  "nonneg_min_observed": 0.00017870392291663428,
  "nonneg_fraction_negative": 0.0,
  "nonneg_any_negative_counterexample": false,
  "identity_self_distance": -1.0248628612430366e-09,
  "identity_dropped_minweight_pt": 1.8583331054866647e-05,
  "identity_dropped_pt_weight_abs": 0.0071954616866516975,
  "triangle_violation": {
    "dim": 2,
    "dAB": 0.03215115889158282,
    "dBC": 0.24986757470231225,
    "dAC": 0.2823767539599753,
    "violation": 0.00035802036608023613,
    "t": 0.23949315574557534
  },
  "VERDICT_symmetry": "VERIFIED",
  "VERDICT_nonneg": "VERIFIED",
  "VERDICT_identity_self": "VERIFIED",
  "VERDICT_no_triangle": "VERIFIED (counterexample found)"
}

====================================================================== 
C3 limits
 ======================================================================
C3: True
{
  "t_to_0_values": [
    0.5869395054733639,
    0.16685886981412046,
    0.05470965693368712,
    0.01631714495844583,
    0.005429931258141618
  ],
  "t_to_0_min_abs": 0.005429931258141618,
  "t_to_inf_values": [
    13.489575682141279,
    13.965129310451179,
    13.999674342094952,
    13.999999999527635,
    14.0,
    14.0
  ],
  "t_to_inf_target_symdiff": 14,
  "t_to_inf_abs_err_at_max_t": 0.0,
  "monotone_large_t": true,
  "VERDICT": "VERIFIED"
}

Saved /home/dineshai/Drives/Code/AllCode/ReproduceICML/papers/icml26-repro-9ylPoHEKed-magnitude-distance/repro/src/../../outputs/core_claims.json

````

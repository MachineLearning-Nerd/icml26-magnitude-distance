"""Run finite numerical proxies for Claims C1-C3 of arXiv 2602.08859.

The bundled implementation compares two independent local numerical paths:
Cholesky factorization and ``numpy.linalg.solve``.  The cited upstream
repository is not bundled, so this script deliberately does not label the
local checks as an official-code cross-check or as theorem proofs.
"""
from __future__ import annotations
import sys, os, json
import numpy as np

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
    """Finite definition check and agreement between two local solvers."""
    diffs_sn = []
    for _ in range(40):
        n = int(RNG.integers(3, 25)); d = int(RNG.integers(1, 6))
        P = RNG.normal(size=(n, d)) * RNG.uniform(0.5, 3.0)
        t = float(RNG.uniform(0.1, 4.0))
        m_cholesky = magnitude(P, t, solver="cholesky")
        m_numpy = magnitude(P, t, solver="numpy")
        diffs_sn.append(abs(m_cholesky - m_numpy))
    # also confirm magnitude_distance definition matches 2*Mag(XuY)-Mag(X)-Mag(Y)
    X = gauss(8, 2, 0, 1); Y = gauss(6, 2, 3, 1); t = 1.0
    XY = np.vstack([X, Y])
    direct = 2.0 * magnitude(XY, t) - magnitude(X, t) - magnitude(Y, t)
    md = magnitude_distance(X, Y, t)
    report["claims"]["C1_definition_exactness"] = {
        "max_abs_cholesky_vs_numpy": float(np.max(diffs_sn)),
        "n_instances": 40,
        "def_check_abs_err": float(abs(direct - md)),
        "official_code_crosscheck_rerun": False,
    }
    ok = float(np.max(diffs_sn)) < 1e-9 and abs(direct - md) < 1e-12
    report["claims"]["C1_definition_exactness"]["VERDICT"] = "PASS" if ok else "FAIL"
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
    res["identity_self_abs_distance"] = float(abs(self_d))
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
    # Direct NumPy solves can differ slightly on ill-conditioned finite
    # matrices; this tolerance is recorded as part of the proxy definition.
    sym_ok = res["symmetry_max_abs_diff"] < 1e-5
    nonneg_ok = res["nonneg_min_observed"] >= -1e-9
    self_ok = res["identity_self_abs_distance"] < 1e-8
    tri_ok = viol is not None
    res["VERDICT_symmetry"] = "PASS" if sym_ok else "FAIL"
    res["VERDICT_nonneg"] = "PASS" if nonneg_ok else "FAIL"
    res["VERDICT_identity_self"] = "PASS" if self_ok else "FAIL"
    res["VERDICT_no_triangle"] = "PASS (counterexample found)" if tri_ok else "FAIL"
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
    res["VERDICT"] = "PASS" if ok else "FAIL"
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

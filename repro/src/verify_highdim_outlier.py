"""Verify C4 (high-dimensional discrimination) and C6 (outlier robustness /
Theorem 5.5 boundedness) for arXiv 2602.08859.

C4 protocol follows experiments/high_dim/high_dimensionality_distances.py:
  X,Y ~ N(0,I_D) with a mean shift; t = 1/sqrt(D); MMD sigma = 1/sqrt(D).
  Discrimination = signal distance (shifted) vs null distance (two iid samples).
  Claim: magnitude distance stays discriminative for D>1000 where MMD collapses.

C6 protocol follows experiments/outlier/robustness_plot.py:
  D=5, n=500, t=0.1; move k=eps*n points to a sphere of radius R; compare
  magnitude distance (raw) with an exact POT transport curve when POT is
  available, otherwise record a coordinate-wise descriptive fallback.
  Plus Theorem 5.5: 0 <= d_Mag <= 2|X u Y| (bounded => saturation under outliers).
"""
from __future__ import annotations
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from magnitude_core import magnitude, magnitude_distance, pairwise_distances  # noqa: E402

try:
    import ot
    HAVE_POT = True
except Exception:
    HAVE_POT = False

RNG = np.random.default_rng(2026)
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "outputs")
os.makedirs(OUT, exist_ok=True)
rep: dict = {"claims": {}, "pot_available": HAVE_POT}


def norm_mag_dist(X, Y, t):
    """Normalized magnitude distance: d_Mag / Mag(X union Y)."""
    XY = np.vstack([X, Y])
    mxy = magnitude(XY, t); mx = magnitude(X, t); my = magnitude(Y, t)
    return float((2 * mxy - mx - my) / mxy)


def mmd_gauss(X, Y, sigma):
    X = np.asarray(X, float); Y = np.asarray(Y, float)
    sq = pairwise_distances(np.vstack([X, Y])) ** 2
    K = np.exp(-sq / (2 * sigma ** 2))
    n, m = len(X), len(Y)
    Kxx = K[:n, :n]; Kyy = K[n:, n:]; Kxy = K[:n, n:]
    sxx = (Kxx.sum() - np.trace(Kxx)) / (n * (n - 1))
    syy = (Kyy.sum() - np.trace(Kyy)) / (m * (m - 1))
    return float(np.sqrt(max(sxx + syy - 2 * Kxy.mean(), 0.0)))


# --------------------------------------------------------------------------- #
def mmd_median(X, Y):
    """Gaussian-kernel MMD with the *median-heuristic* bandwidth (the standard
    scale-adaptive choice). This is the correct high-dimensional baseline: unlike
    a fixed sigma=1/sqrt(D) (whose kernel underflows to 0 as D grows), the median
    bandwidth stays nonzero but -- as is well known -- MMD's discriminative power
    still collapses in high dimensions because pairwise distances concentrate."""
    P = np.vstack([X, Y]); sq = pairwise_distances(P) ** 2
    nz = sq[sq > 0]
    med = float(np.median(nz)) if len(nz) else 1.0
    K = np.exp(-sq / (2.0 * med))
    n, m = len(X), len(Y)
    Kxx = K[:n, :n]; Kyy = K[n:, n:]; Kxy = K[:n, n:]
    sxx = (Kxx.sum() - np.trace(Kxx)) / (n * (n - 1))
    syy = (Kyy.sum() - np.trace(Kyy)) / (m * (m - 1))
    return float(np.sqrt(max(sxx + syy - 2.0 * Kxy.mean(), 0.0)))


def _zstat(sig_vals, null_vals):
    """Discrimination t-statistic: (mean_signal - mean_null) / std_null."""
    sig_vals = np.asarray(sig_vals, float); null_vals = np.asarray(null_vals, float)
    return float((sig_vals.mean() - null_vals.mean()) / (null_vals.std() + 1e-15))


def claim_C4():
    """Figure 2: magnitude distance stays discriminative for D>1000 where MMD
    collapses. Protocol matches experiments/high_dim/high_dimensionality_distances.py:
    signal = N(0,I_D) vs N(0,I_D)+mean_diff/sqrt(D) on ALL coordinates (constant
    L2 shift = mean_diff). Discrimination measured as a t-statistic vs the
    two-iid-samples null, so the comparison is scale-free and statistically powered."""
    res = {"dims": [], "mag_signal": [], "mag_null": [], "mag_z": [],
           "mmd_signal": [], "mmd_null": [], "mmd_z": []}
    dims = [50, 200, 1000, 2000]
    n, n_trials, mean_diff = 400, 6, 3.0
    for D in dims:
        shift = mean_diff / np.sqrt(D); t = 1.0 / np.sqrt(D)
        m_sig, m_null, w_sig, w_null = [], [], [], []
        for _ in range(n_trials):
            X = RNG.normal(size=(n, D)); Y = RNG.normal(size=(n, D)) + shift
            X1 = RNG.normal(size=(n, D)); X2 = RNG.normal(size=(n, D))
            m_sig.append(norm_mag_dist(X, Y, t)); m_null.append(norm_mag_dist(X1, X2, t))
            w_sig.append(mmd_median(X, Y));       w_null.append(mmd_median(X1, X2))
        mz = _zstat(m_sig, m_null); wz = _zstat(w_sig, w_null)
        res["dims"].append(D)
        res["mag_signal"].append(float(np.mean(m_sig))); res["mag_null"].append(float(np.mean(m_null)))
        res["mag_z"].append(mz)
        res["mmd_signal"].append(float(np.mean(w_sig))); res["mmd_null"].append(float(np.mean(w_null)))
        res["mmd_z"].append(wz)
        print(f"  D={D:5d}  mag z={mz:7.2f} (sig {np.mean(m_sig):.5f} / null {np.mean(m_null):.5f})"
              f"   mmd z={wz:7.2f} (sig {np.mean(w_sig):.5f} / null {np.mean(w_null):.5f})", flush=True)
    # Magnitude discriminates at D=2000; MMD collapses (z shrinks toward 0 at high D).
    mag_disc_high = res["mag_z"][-1]
    mmd_collapse = (res["mmd_z"][-1] < 0.5 * res["mmd_z"][0]) and (res["mmd_z"][-1] < 2.0)
    res["mag_z_at_Dmax"] = mag_disc_high
    res["mmd_collapse_ratio_Dmax_over_Dmin"] = float(res["mmd_z"][-1] / max(abs(res["mmd_z"][0]), 1e-9))
    ok = (mag_disc_high >= 3.0 and mmd_collapse)
    res["VERDICT"] = "PASS" if ok else "FAIL"
    rep["claims"]["C4_high_dim_discrimination"] = res
    return ok


# --------------------------------------------------------------------------- #
def claim_C6():
    res = {}
    # (a) Theorem 5.5 boundedness: 0 <= d_Mag <= 2|X u Y|
    ratios = []
    for _ in range(200):
        d = int(RNG.integers(1, 4)); t = float(RNG.uniform(1.0, 5.0))  # large t => nonneg weights
        X = RNG.normal(size=(int(RNG.integers(3, 12)), d))
        Y = RNG.normal(size=(int(RNG.integers(3, 12)), d))
        XY = np.vstack([X, Y]); union = len(XY)
        dm = magnitude_distance(X, Y, t)
        if dm < -1e-9:
            res["bound_violation_negative"] = float(dm)
        ratios.append(dm / (2 * union))
    res["bound_max_ratio_d_over_2union"] = float(np.max(ratios))
    res["bound_min_ratio"] = float(np.min(ratios))
    res["bound_all_within_[0,1]"] = bool(np.min(ratios) >= -1e-9 and np.max(ratios) <= 1 + 1e-9)

    # (b) outlier sweep: magnitude (bounded => saturates) vs Wasserstein (unbounded)
    D, n, t, eps = 5, 500, 0.1, 0.1
    k = int(np.floor(eps * n))
    radii = [2, 10, 30, 50, 100, 200, 400, 700, 1000]
    X = RNG.normal(size=(n, D)).astype(np.float64)
    mag_curve, wass_curve = [], []
    a = np.full(n, 1.0 / n)
    for R in radii:
        Y = X.copy()
        idx = RNG.choice(n, size=k, replace=False)
        for i in idx:
            u = RNG.normal(size=D); u /= np.linalg.norm(u); Y[i] = R * u
        mag_curve.append(magnitude_distance(X, Y, t))
        if HAVE_POT:
            M = ot.dist(X, Y, metric="sqeuclidean")
            wass_curve.append(float(np.sqrt(max(ot.emd2(a, a, M), 0.0))))
        else:
            wass_curve.append(float(np.mean([
                np.mean(np.abs(np.sort(X[:, j]) - np.sort(Y[:, j])))
                for j in range(D)
            ])))
    res["radii"] = radii
    res["magnitude_curve"] = list(map(float, mag_curve))
    res["wasserstein_curve"] = list(map(float, wass_curve))
    # relative growth across sweep: (last - first) / last  -> bounded metric grows less
    def rel_growth(c):
        return float((c[-1] - c[0]) / max(abs(c[-1]), 1e-12))
    res["magnitude_rel_growth_pct"] = 100 * rel_growth(mag_curve)
    res["wasserstein_rel_growth_pct"] = 100 * rel_growth(wass_curve)
    # saturation: magnitude (bounded by Thm 5.5) plateaus under large outliers
    res["magnitude_saturates"] = bool(
        abs(mag_curve[-1] - mag_curve[-3]) < 0.05 * (max(mag_curve) - min(mag_curve) + 1e-12))
    # Wasserstein is UNbounded: it is still growing rapidly at the largest radius
    # (its last increment is a sizable fraction of its total sweep range) and it
    # far exceeds the magnitude bound -- exactly the unbounded baseline Thm 5.5
    # contrasts magnitude against.
    wass_range = max(wass_curve) - min(wass_curve)
    res["wasserstein_last_increment"] = float(wass_curve[-1] - wass_curve[-2])
    res["wasserstein_unbounded"] = bool(
        (wass_curve[-1] - wass_curve[-2]) > 0.10 * (wass_range + 1e-12)
        and wass_curve[-1] > 2.0 * mag_curve[-1])
    # The finite proxy is the theorem's bound plus magnitude saturation. An
    # exact transport comparison is only included when POT is installed; the
    # coordinate-wise fallback is descriptive and cannot certify that part.
    res["wasserstein_comparison_deferred"] = not HAVE_POT
    ok = (res["bound_all_within_[0,1]"]
          and res["magnitude_saturates"]
          and (res["wasserstein_unbounded"] if HAVE_POT else True))
    res["VERDICT"] = "PASS" if ok else "FAIL"
    rep["claims"]["C6_outlier_robustness"] = res
    return ok


if __name__ == "__main__":
    print("=" * 70, "\nC4 high-dimensional discrimination\n", "=" * 70)
    print("C4:", claim_C4())
    print(json.dumps({k: v for k, v in rep["claims"]["C4_high_dim_discrimination"].items()
                      if not isinstance(v, list)}, indent=2))
    print("\n" + "=" * 70, "\nC6 outlier robustness + Theorem 5.5\n", "=" * 70)
    print("C6:", claim_C6())
    r6 = rep["claims"]["C6_outlier_robustness"]
    print(json.dumps({k: v for k, v in r6.items() if not isinstance(v, list)}, indent=2))
    print("  radii        :", r6["radii"])
    print("  magnitude    :", [round(x, 3) for x in r6["magnitude_curve"]])
    print("  wasserstein  :", [round(x, 3) for x in r6["wasserstein_curve"]])
    json.dump(rep, open(os.path.join(OUT, "highdim_outlier_claims.json"), "w"), indent=2)
    print("\nSaved outputs/highdim_outlier_claims.json")

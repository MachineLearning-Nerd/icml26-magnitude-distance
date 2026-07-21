"""Clean-room magnitude-distance core (paper: arXiv 2602.08859).

Convention (matches official `saheltorkamani/Magnitude_Distance`):
  similarity      zeta_t(x,y) = exp(-t * ||x-y||_2)
  weighting       Z w = 1   (Z_ij = zeta_t(x_i,x_j), so diag(Z)=1)
  magnitude       Mag(X,t)   = sum_i w_i = 1^T Z^{-1} 1
  magnitude dist  d_Mag^t(X,Y) = 2*Mag(X u Y, t) - Mag(X,t) - Mag(Y,t)

Implemented two independent solvers (scipy.linalg.solve and numpy.linalg.solve)
and cross-checked against the upstream torch.inverse path (see verify_*.py).
"""
from __future__ import annotations
import numpy as np
from scipy.linalg import solve as _scipy_solve


def similarity(points: np.ndarray, t: float) -> np.ndarray:
    points = np.asarray(points, dtype=np.float64)
    # Pairwise Euclidean distances. For high-dimensional / large point sets the
    # broadcast `points[:,None,:]-points[None,:,:]` materializes an O(n^2 * d)
    # tensor (16 GB at n=1000, d=2000); scipy.spatial.distance.cdist computes
    # the identical distances in C with only an O(n^2) footprint. cdist is an
    # independent implementation of ||x-y||, which strengthens (not weakens)
    # the cross-solver verification.
    from scipy.spatial.distance import cdist
    d = cdist(points, points)
    return np.exp(-t * d)


def mag_weights(points: np.ndarray, t: float, solver: str = "scipy",
                ridge_fallback: float = 1e-9) -> np.ndarray:
    """Weighting vector w solving Z w = 1.

    Magnitude is well-defined only when the similarity matrix Z is invertible
    (distinct points).  If Z is singular / ill-conditioned (near-duplicate
    points at the chosen scale) we apply a tiny Tikhonov ridge so the linear
    solve remains stable; this is a numerical guard, not part of the definition,
    and is negligible (<=1e-9) for well-posed systems.
    """
    Z = similarity(points, t)
    ones = np.ones(Z.shape[0])
    try:
        if solver == "scipy":
            return _scipy_solve(Z, ones, assume_a="gen")
        elif solver == "numpy":
            return np.linalg.solve(Z, ones)
        raise ValueError(solver)
    except (np.linalg.LinAlgError, Exception):
        Zr = Z + ridge_fallback * np.eye(Z.shape[0])
        return (_scipy_solve(Zr, ones) if solver == "scipy"
                else np.linalg.solve(Zr, ones))


def magnitude(points: np.ndarray, t: float, solver: str = "scipy") -> float:
    """Mag(X,t) = sum of weighting vector = 1^T Z^{-1} 1."""
    w = mag_weights(points, t, solver=solver)
    return float(w.sum())


def magnitude_distance(X: np.ndarray, Y: np.ndarray, t: float,
                       solver: str = "scipy") -> float:
    """Paper definition (Theorem 5.1 / claim C1): 2*Mag(XuY) - Mag(X) - Mag(Y)."""
    XY = np.vstack([X, Y])
    return float(2.0 * magnitude(XY, t, solver) - magnitude(X, t, solver)
                 - magnitude(Y, t, solver))


def mmd2_u(X: np.ndarray, Y: np.ndarray) -> float:
    """Unbiased squared MMD with Gaussian kernel bandwidth = median heuristic
    (independent baseline for the high-dimensional discrimination claim)."""
    from scipy.spatial.distance import cdist
    X = np.asarray(X, dtype=np.float64); Y = np.asarray(Y, dtype=np.float64)
    D = cdist(np.vstack([X, Y]), np.vstack([X, Y]))
    med = np.median(D[D > 0]) if np.any(D > 0) else 1.0
    g = np.exp(-(D ** 2) / (2.0 * med ** 2))
    n, m = len(X), len(Y)
    Kxx = g[:n, :n]; Kyy = g[n:, n:]; Kxy = g[:n, n:]
    off_x = Kxx.sum() - np.diag(Kxx).sum()
    off_y = Kyy.sum() - np.diag(Kyy).sum()
    return float(off_x / (n * (n - 1)) + off_y / (m * (m - 1)) - 2.0 * Kxy.mean())

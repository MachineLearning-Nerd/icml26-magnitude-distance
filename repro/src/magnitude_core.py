"""Clean-room finite-proxy core for arXiv 2602.08859.

Convention (matches official `saheltorkamani/Magnitude_Distance`):
  similarity      zeta_t(x,y) = exp(-t * ||x-y||_2)
  weighting       Z w = 1   (Z_ij = zeta_t(x_i,x_j), so diag(Z)=1)
  magnitude       Mag(X,t)   = sum_i w_i = 1^T Z^{-1} 1
  magnitude dist  d_Mag^t(X,Y) = 2*Mag(X u Y, t) - Mag(X,t) - Mag(Y,t)

Implemented two independent local numerical paths (Cholesky factorization and
direct ``numpy.linalg.solve``).  The cited upstream implementation is not
bundled; the verification records therefore remain finite numerical proxies.
"""
from __future__ import annotations
import numpy as np


def pairwise_distances(points: np.ndarray, other: np.ndarray | None = None) -> np.ndarray:
    """Compute Euclidean distances in row blocks without an O(n^2 d) tensor."""
    points = np.asarray(points, dtype=np.float64)
    other = points if other is None else np.asarray(other, dtype=np.float64)
    point_sq = np.sum(points * points, axis=1)
    other_sq = np.sum(other * other, axis=1)
    result = np.empty((len(points), len(other)), dtype=np.float64)
    block = 128
    for start in range(0, len(points), block):
        stop = min(start + block, len(points))
        squared = (
            point_sq[start:stop, None]
            + other_sq[None, :]
            - 2.0 * points[start:stop] @ other.T
        )
        result[start:stop] = np.sqrt(np.maximum(squared, 0.0))
    return result


def similarity(points: np.ndarray, t: float) -> np.ndarray:
    """Return the paper's exponential similarity matrix."""
    return np.exp(-t * pairwise_distances(points))


def _cholesky_solve(matrix: np.ndarray, rhs: np.ndarray) -> np.ndarray:
    lower = np.linalg.cholesky(matrix)
    y = np.linalg.solve(lower, rhs)
    return np.linalg.solve(lower.T, y)


def mag_weights(points: np.ndarray, t: float, solver: str = "numpy",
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
        if solver in ("cholesky", "scipy"):
            return _cholesky_solve(Z, ones)
        elif solver == "numpy":
            return np.linalg.solve(Z, ones)
        raise ValueError(solver)
    except (np.linalg.LinAlgError, ValueError):
        Zr = Z + ridge_fallback * np.eye(Z.shape[0])
        if solver in ("cholesky", "scipy"):
            try:
                return _cholesky_solve(Zr, ones)
            except np.linalg.LinAlgError:
                return np.linalg.lstsq(Zr, ones, rcond=None)[0]
        try:
            return np.linalg.solve(Zr, ones)
        except np.linalg.LinAlgError:
            return np.linalg.lstsq(Zr, ones, rcond=None)[0]


def magnitude(points: np.ndarray, t: float, solver: str = "numpy") -> float:
    """Mag(X,t) = sum of weighting vector = 1^T Z^{-1} 1."""
    w = mag_weights(points, t, solver=solver)
    return float(w.sum())


def magnitude_distance(X: np.ndarray, Y: np.ndarray, t: float,
                       solver: str = "numpy") -> float:
    """Paper definition (Theorem 5.1 / claim C1): 2*Mag(XuY) - Mag(X) - Mag(Y)."""
    XY = np.vstack([X, Y])
    return float(2.0 * magnitude(XY, t, solver) - magnitude(X, t, solver)
                 - magnitude(Y, t, solver))


def mmd2_u(X: np.ndarray, Y: np.ndarray) -> float:
    """Unbiased squared MMD with Gaussian kernel bandwidth = median heuristic
    (independent baseline for the high-dimensional discrimination claim)."""
    X = np.asarray(X, dtype=np.float64); Y = np.asarray(Y, dtype=np.float64)
    D = pairwise_distances(np.vstack([X, Y]))
    med = np.median(D[D > 0]) if np.any(D > 0) else 1.0
    g = np.exp(-(D ** 2) / (2.0 * med ** 2))
    n, m = len(X), len(Y)
    Kxx = g[:n, :n]; Kyy = g[n:, n:]; Kxy = g[:n, n:]
    off_x = Kxx.sum() - np.diag(Kxx).sum()
    off_y = Kyy.sum() - np.diag(Kyy).sum()
    return float(off_x / (n * (n - 1)) + off_y / (m * (m - 1)) - 2.0 * Kxy.mean())

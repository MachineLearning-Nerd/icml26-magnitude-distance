"""Find a triangle-inequality counterexample for d_Mag in D>1 (Theorem 5.2).

Triangle holds in 1D (Prop B.7) but fails for D>1 (Lemma B.6: equivalent to
magnitude submodularity, which fails in general).  Any counterexample in D>1
suffices to verify the 'no triangle inequality for D>1' claim.
"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from magnitude_core import magnitude, magnitude_distance

RNG = np.random.default_rng(7)
found = None


def trial(A, B, C, t):
    return (magnitude_distance(A, C, t),
            magnitude_distance(A, B, t) + magnitude_distance(B, C, t))


# (1) structured B = empty-set case: violation iff Mag(A u C) > Mag(A)+Mag(C)
for D in [2, 3, 5, 10, 50, 100, 500]:
    for it in range(300):
        t = float(RNG.choice([1.0, 2.0, 3.0, 5.0, 8.0]))
        # two well-separated clusters
        na = int(RNG.integers(2, 6)); nc = int(RNG.integers(2, 6))
        A = RNG.normal(size=(na, D)) * 0.3 + 2.0
        C = RNG.normal(size=(nc, D)) * 0.3 - 2.0
        magA = magnitude(A, t); magC = magnitude(C, t); magAC = magnitude(np.vstack([A, C]), t)
        if magAC > magA + magC + 1e-6:                      # B = empty => triangle fails
            dAC, dsum = trial(A, np.zeros((0, D)), C, t)
            if dAC > dsum + 1e-6:
                found = {"D": D, "t": t, "structure": "B=empty (two separated clusters)",
                         "magA": float(magA), "magC": float(magC), "magAuC": float(magAC),
                         "dAC": float(dAC), "dA0+d0C": float(dsum),
                         "violation": float(dAC - dsum)}
                break
    if found:
        break

# (2) generic random multi-point search in D>1
if not found:
    for D in [2, 3, 4, 5, 8]:
        for it in range(20000):
            t = float(RNG.uniform(0.3, 6.0))
            na, nb, nc = (int(RNG.integers(2, 5)) for _ in range(3))
            A = RNG.normal(size=(na, D)); B = RNG.normal(size=(nb, D)); C = RNG.normal(size=(nc, D))
            dAC, dsum = trial(A, B, C, t)
            if dAC > dsum + 1e-6:
                found = {"D": D, "t": t, "structure": "generic random",
                         "sizes": [na, nb, nc], "dAC": float(dAC),
                         "dAB+dBC": float(dsum), "violation": float(dAC - dsum)}
                break
        if found:
            break

print(json.dumps({"found": found is not None, "counterexample": found}, indent=2))
if found:
    json.dump(found, open(os.path.join(os.path.dirname(__file__), "..", "..", "outputs",
                                       "triangle_counterexample.json"), "w"), indent=2)
    print("\nSaved outputs/triangle_counterexample.json")

# Overview

**Magnitude Distance: A Geometric Measure of Dataset Similarity** defines a
finite-set dissimilarity from the magnitude of an exponential-similarity
matrix. The paper studies axioms, scale limits, high-dimensional behavior,
MagGN generative training, and outlier robustness.

This repository is an independent finite-proxy audit. It is not the authors'
implementation and does not claim to reproduce the paper's theorems or full
experiments.

| Claim | Finite-proxy result |
| --- | --- |
| C1 definition | Pass: two local solver paths agree to 3.55e-15 across 40 cases |
| C2 axiomatic behavior | Pass under a 1e-5 finite symmetry tolerance; triangle counterexample found |
| C3 scale limits | Pass on one finite pair and scale grid |
| C4 high-dimensional discrimination | Fail against median-heuristic MMD |
| C5 MagGN speedup | Deferred: matching GAN training is absent |
| C6 outlier bound | Pass for finite bound/saturation; exact transport comparison deferred |

Overall: **4/6 finite proxies pass, 0/6 paper claims verified, INCONCLUSIVE**.

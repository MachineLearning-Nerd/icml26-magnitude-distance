# C1 — Definition

**Paper reference:** Definition 4.2

The audit evaluates
`d_Mag^t(X,Y) = 2 Mag(X union Y,t) - Mag(X,t) - Mag(Y,t)`, with
`Mag(X,t) = 1^T Z^-1 1` and
`Z_ij = exp(-t ||x_i-x_j||_2)`.

The finite proxy generates 40 seeded point sets, solves the same systems
through Cholesky and direct NumPy paths, and checks the definition identity.

- Solver-agreement maximum absolute difference: **3.55e-15**
- Definition identity absolute error: **0.0**
- Official-code cross-check rerun: **false**; the upstream snapshot is linked,
  not bundled.

Status: **FINITE_DEFINITION_PROXY — pass**. This does not prove Definition 4.2
for all finite sets.

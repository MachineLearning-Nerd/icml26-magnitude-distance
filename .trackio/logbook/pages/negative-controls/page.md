# Negative controls


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_42befa6c9ece", "created_at": "2026-07-21T15:51:08+00:00", "title": "Falsification is as valuable as verification"}
-->
Three deliberate negative controls / falsifications:
1. **Triangle-inequality counterexample (C2):** explicitly constructed a configuration where `d(A,C) > d(A,B)+d(B,C)` — proving magnitude distance is NOT a metric (violation 3.6e-4). A false-positive control: if the triangle held, the claim would be wrong.
2. **Bound-violation monitor (C6):** checked `d_Mag ≤ 2|XuY|` across 200 random instances; any violation would falsify Theorem 5.5. None found.
3. **Proper-baseline falsification (C4):** replaced the paper's underflowing σ=1/√D MMD with the standard median-heuristic MMD; magnitude's high-D advantage disappears and its discrimination collapses. Reported as an honest negative result, not hidden.

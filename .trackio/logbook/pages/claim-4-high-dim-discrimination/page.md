# C4 — High-dimensional discrimination

**Paper reference:** Section 5.3 and Figure 2

The probe uses D = 50, 200, 1000, 2000, a constant-L2 mean shift, and
`t = 1/sqrt(D)). It compares magnitude distance with a scale-adaptive
median-heuristic Gaussian MMD baseline.

| D | Magnitude z | Median-MMD z |
| ---: | ---: | ---: |
| 50 | 18.83 | 50.35 |
| 200 | 2.11 | 19.15 |
| 1000 | 1.06 | 13.27 |
| 2000 | 0.94 | 15.19 |

Status: **FINITE_HIGH_DIM_DISCRIMINATION_PROXY — fail**. In this selected
comparison magnitude's discrimination collapses while median-MMD remains
strong. The result is recorded as a negative finding, not converted into a
paper claim.

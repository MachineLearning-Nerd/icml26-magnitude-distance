# Claim 5 — MagGN speedup


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_94fa59935fcd", "created_at": "2026-07-21T15:50:45+00:00", "title": "C5: Table 1 — DEFERRED"}
-->
**Claim:** MagGN (generative model trained with multi-scale magnitude-distance loss) achieves 11.97× training speedup over WGAN on MNIST.

**Deferred.** Requires training two GANs (MagGN vs WGAN) on MNIST — out of CPU scope and not required for the ≥5-claim target. The magnitude-distance *loss* machinery (C1–C3, C6) is verified; the GAN-training speedup is not.

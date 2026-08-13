# Negative controls

1. **Triangle inequality:** C2 searches for, and records, a dimension-2
   counterexample. This prevents accidentally describing magnitude distance as
   a metric.
2. **High-dimensional baseline:** C4 replaces the paper's potentially
   underflowing fixed-bandwidth comparison with median-heuristic MMD. The
   claimed high-dimensional advantage does not survive this selected baseline.
3. **Transport dependency:** C6 does not silently treat a coordinate-wise
   fallback as exact optimal transport. The exact comparison remains deferred
   without POT.
4. **Paper-level flags:** the gate rejects any ledger that marks a paper claim
   verified without the required full evidence.

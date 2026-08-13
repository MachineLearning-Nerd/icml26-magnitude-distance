"""Canonical six-claim finite-proxy audit for arXiv 2602.08859.

This entry point runs the two bundled deterministic verifier modules and
normalizes their measurements into one conservative claim ledger. A finite
proxy passing is never promoted to paper_claim_verified.
"""
from __future__ import annotations

import json
import runpy
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "repro" / "src"
OUT = ROOT / "outputs"
OUT.mkdir(parents=True, exist_ok=True)


def run_verifier(path: Path) -> None:
    runpy.run_path(str(path), run_name="__main__")


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


run_verifier(SRC / "verify_core_claims.py")
run_verifier(SRC / "verify_highdim_outlier.py")

core = json.loads((OUT / "core_claims.json").read_text(encoding="utf-8"))
highdim = json.loads((OUT / "highdim_outlier_claims.json").read_text(encoding="utf-8"))
c1 = core["claims"]["C1_definition_exactness"]
c2 = core["claims"]["C2_axiomatic_properties"]
c3 = core["claims"]["C3_limits"]
c4 = highdim["claims"]["C4_high_dim_discrimination"]
c6 = highdim["claims"]["C6_outlier_robustness"]

triangle = c2.get("triangle_violation")
if triangle is not None:
    write_json(
        OUT / "triangle_counterexample.json",
        {
            "source": "repro/src/verify_core_claims.py",
            "paper_reference": "Theorem 5.2: no triangle inequality in dimension greater than one",
            "counterexample": triangle,
        },
    )

claims = {
    "c1_definition": {
        "title": "Finite definition and solver-agreement proxy",
        "paper_reference": "Definition 4.2",
        "status": "FINITE_DEFINITION_PROXY",
        "finite_proxy_passed": c1["VERDICT"] == "PASS",
        "paper_claim_verified": False,
        "evidence": {
            "max_abs_cholesky_vs_numpy": c1["max_abs_cholesky_vs_numpy"],
            "definition_identity_abs_error": c1["def_check_abs_err"],
            "instances": c1["n_instances"],
            "official_code_crosscheck_rerun": False,
        },
        "limitations": [
            "The official implementation is referenced but not bundled in this clone.",
            "Finite solver agreement does not prove the general definition or theorem statements.",
        ],
    },
    "c2_axiomatic": {
        "title": "Finite axiomatic-property proxy and triangle counterexample",
        "paper_reference": "Theorem 5.2",
        "status": "FINITE_AXIOMATIC_PROXY",
        "finite_proxy_passed": all(
            c2[key] == "PASS"
            for key in [
                "VERDICT_symmetry",
                "VERDICT_nonneg",
                "VERDICT_identity_self",
            ]
        ) and c2["triangle_violation"] is not None,
        "paper_claim_verified": False,
        "evidence": {
            "symmetry_max_abs_diff": c2["symmetry_max_abs_diff"],
            "symmetry_tolerance": 1e-5,
            "nonneg_min_observed": c2["nonneg_min_observed"],
            "nonneg_negative_instances": c2["nonneg_fraction_negative"],
            "identity_self_abs_distance": c2["identity_self_abs_distance"],
            "triangle_counterexample": c2["triangle_violation"],
        },
        "limitations": [
            "Random finite checks do not establish the theorem for all finite sets.",
            "The identity check exercises exact self-distance, not the full magnitude-equivalence characterization.",
            "The triangle counterexample is a negative control, not a proof of every stated axiom.",
        ],
    },
    "c3_limits": {
        "title": "Finite scale-limit proxy",
        "paper_reference": "Theorem 5.3",
        "status": "FINITE_LIMIT_PROXY",
        "finite_proxy_passed": c3["VERDICT"] == "PASS",
        "paper_claim_verified": False,
        "evidence": {
            "t_to_0_values": c3["t_to_0_values"],
            "t_to_0_min_abs": c3["t_to_0_min_abs"],
            "t_to_inf_values": c3["t_to_inf_values"],
            "t_to_inf_target_symdiff": c3["t_to_inf_target_symdiff"],
            "t_to_inf_abs_err_at_max_t": c3["t_to_inf_abs_err_at_max_t"],
            "monotone_large_t": c3["monotone_large_t"],
        },
        "limitations": [
            "The limits are sampled on one finite pair of disjoint sets and a finite scale grid.",
            "A numerical trend does not prove the asymptotic theorem.",
        ],
    },
    "c4_high_dim_discrimination": {
        "title": "Finite high-dimensional discrimination proxy",
        "paper_reference": "Section 5.3 and Figure 2",
        "status": "FINITE_HIGH_DIM_DISCRIMINATION_PROXY",
        "finite_proxy_passed": c4["VERDICT"] == "PASS",
        "paper_claim_verified": False,
        "evidence": {
            "protocol": "constant-L2 mean shift; t=1/sqrt(D); median-heuristic Gaussian MMD baseline",
            "dims": c4["dims"],
            "magnitude_z": c4["mag_z"],
            "median_mmd_z": c4["mmd_z"],
            "magnitude_z_at_max_dimension": c4["mag_z_at_Dmax"],
            "mmd_collapse_ratio_max_over_min": c4["mmd_collapse_ratio_Dmax_over_Dmin"],
        },
        "limitations": [
            "This is a finite CPU comparison, not a reproduction of every Figure 2 setting.",
            "The median-heuristic baseline is recorded because the paper's fixed bandwidth can underflow in high dimension.",
            "The selected run does not support the paper's high-dimensional advantage against this baseline.",
        ],
    },
    "c5_maggn_speedup": {
        "title": "MagGN training-speed comparison",
        "paper_reference": "Section 6, Section 7, and Table 1",
        "status": "DEFERRED_GPU_EXPERIMENT",
        "finite_proxy_passed": False,
        "paper_claim_verified": False,
        "evidence": {
            "implemented": False,
            "reason": "The MNIST MagGN/WGAN training run, checkpoints, and GPU timing harness are not bundled.",
            "reported_paper_speedup": "11.97x",
        },
        "limitations": [
            "No local result should be read as confirmation of the reported speedup.",
            "A faithful test requires matching data, models, training schedules, hardware, and timing procedure.",
        ],
    },
    "c6_outlier_bound": {
        "title": "Finite bounded-outlier-sensitivity proxy",
        "paper_reference": "Theorem 5.5 and Section 5.4",
        "status": "FINITE_OUTLIER_BOUND_PROXY",
        "finite_proxy_passed": c6["VERDICT"] == "PASS",
        "paper_claim_verified": False,
        "evidence": {
            "bound_max_ratio_d_over_2union": c6["bound_max_ratio_d_over_2union"],
            "bound_min_ratio": c6["bound_min_ratio"],
            "bound_all_within_0_1": c6["bound_all_within_[0,1]"],
            "radii": c6["radii"],
            "magnitude_curve": c6["magnitude_curve"],
            "wasserstein_curve": c6["wasserstein_curve"],
            "magnitude_saturates": c6["magnitude_saturates"],
            "wasserstein_unbounded": c6["wasserstein_unbounded"],
            "wasserstein_comparison_deferred": c6["wasserstein_comparison_deferred"],
            "wasserstein_backend": "POT emd2" if highdim.get("pot_available") else "coordinate-wise empirical 1-Wasserstein fallback",
        },
        "limitations": [
            "The inequality and outlier sweep are finite numerical checks, not a proof of Theorem 5.5.",
            "The exact transport comparison is deferred without POT; the local coordinate-wise fallback is descriptive only.",
        ],
    },
}

finite_passed = sum(item["finite_proxy_passed"] for item in claims.values())
verdict = {
    "schema_version": 2,
    "paper": {
        "title": "Magnitude Distance: A Geometric Measure of Dataset Similarity",
        "authors": ["Sahel Torkamani", "Henry Gouk", "Rik Sarkar"],
        "arxiv": "https://arxiv.org/abs/2602.08859",
        "openreview": "https://openreview.net/forum?id=9ylPoHEKed",
    },
    "scope": "finite_proxy_audit",
    "generated_on": date.today().isoformat(),
    "source_references": {
        "official_code": "https://github.com/saheltorkamani/Magnitude_Distance/tree/51fa3580f12a25d327e64569ab9a6055b174d0ef",
        "official_code_bundled": False,
        "independent_verifier": "https://github.com/aidos-lab/magnipy",
    },
    "claims": claims,
    "summary": {
        "finite_proxies_passed": finite_passed,
        "finite_proxies_total": len(claims),
        "paper_claims_verified": 0,
        "paper_claims_total": len(claims),
        "overall": "INCONCLUSIVE",
    },
}
write_json(OUT / "verdict.json", verdict)
print(
    f"Finite proxies: {finite_passed}/{len(claims)}; "
    "paper claims: 0/6; overall: INCONCLUSIVE"
)

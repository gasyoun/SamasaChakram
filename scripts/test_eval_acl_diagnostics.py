"""Unit and parity tests for ACL/ARR uplift diagnostics (power, clustering, fertility)."""

from __future__ import annotations

import json
import math
from pathlib import Path

from scripts import eval_acl_diagnostics as diag
from scripts._stats import (
    cluster_bootstrap_ci,
    clustered_se,
    mde_paired_d,
    mde_paired_mcnemar,
    mde_proportion,
    mde_spearman,
    mde_two_proportions,
    norm_cdf,
    norm_ppf,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_norm_cdf_ppf_roundtrip() -> None:
    for p in (0.01, 0.025, 0.2, 0.5, 0.8, 0.975, 0.99):
        assert math.isclose(norm_cdf(norm_ppf(p)), p, abs_tol=1e-7)
    assert math.isclose(norm_ppf(0.975), 1.959964, abs_tol=1e-5)


def test_mde_monotonicity_in_n() -> None:
    p_small = mde_proportion(18, 0.50)
    p_mid = mde_proportion(100, 0.50)
    p_large = mde_proportion(1000, 0.50)
    assert p_small is not None and p_mid is not None and p_large is not None
    assert p_small > p_mid > p_large

    t_50 = mde_two_proportions(50, 50, 0.70)
    t_200 = mde_two_proportions(200, 200, 0.70)
    assert t_50 is not None and t_200 is not None and t_50 > t_200

    assert (mde_paired_mcnemar(200, 0.27) or 1.0) < (mde_paired_mcnemar(50, 0.27) or 0.0)
    assert (mde_spearman(50) or 1.0) < (mde_spearman(18) or 0.0)
    assert (mde_paired_d(34) or 1.0) < (mde_paired_d(20) or 0.0)
    assert mde_spearman(3) is None
    assert mde_paired_d(3) is None


def test_clustered_se_singleton_identity_and_icc() -> None:
    # Singleton clusters (G == N) must match naive SE identically.
    vals = [1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 1.0, 1.0]
    cids = [f"c{i}" for i in range(len(vals))]
    res = clustered_se(vals, cids)
    assert res["n_clusters"] == len(vals)
    assert res["naive_se"] == res["clustered_se"]
    assert res["deff"] == 1.0

    # Strongly positive intracluster correlation must inflate SE (DEFF > 1).
    pos_vals = [1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0]
    pos_cids = ["a", "a", "b", "b", "c", "c", "d", "d"]
    pos_res = clustered_se(pos_vals, pos_cids)
    assert pos_res["deff"] is not None and pos_res["deff"] > 1.5
    assert pos_res["clustered_se"] > pos_res["naive_se"]

    # Negative intracluster correlation (perfectly balanced clusters) shrinks SE (DEFF < 1).
    neg_vals = [1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0]
    neg_cids = ["a", "a", "b", "b", "c", "c", "d", "d"]
    neg_res = clustered_se(neg_vals, neg_cids)
    assert neg_res["deff"] == 0.0


def test_cluster_bootstrap_deterministic() -> None:
    vals = [1.0, 1.0, 0.0, 0.0, 1.0, 0.0, 1.0, 1.0]
    cids = ["g1", "g1", "g2", "g2", "g3", "g3", "g4", "g4"]
    a = cluster_bootstrap_ci(vals, cids, n_boot=300, seed=17)
    b = cluster_bootstrap_ci(vals, cids, n_boot=300, seed=17)
    assert a == b
    assert 0.0 <= a[0] <= a[1] <= 1.0


def test_committed_acl_report_parity() -> None:
    json_path = REPO_ROOT / "reports" / "acl_uplift_power_cluster_fertility_2026-12-25.json"
    md_path = REPO_ROOT / "reports" / "ACL_UPLIFT_POWER_CLUSTER_FERTILITY_2026-12-25.md"
    assert json_path.exists() and md_path.exists()

    committed = json.loads(json_path.read_text(encoding="utf-8"))
    # Re-verify lightweight sections & pinned input hashes offline (no Node required here).
    assert committed["metric_signature"].startswith("norm=NFC(")
    assert committed["clustering"]["drumam_ood_hints"]["n_checks"] == 300
    assert committed["clustering"]["drumam_ood_hints"]["n_compounds"] == 100
    assert committed["clustering"]["sc_h7_dcs_sandhi"]["n_total"] == 200
    assert committed["clustering"]["sc_h7_dcs_sandhi"]["n_files"] == 160
    assert committed["clustering"]["sc_h2_frozen_gold"]["n_total"] == 100
    assert all(c["status"] == "PASS" for c in committed["citations"])

    # Verify input SHA-256 digests match current tree files.
    live_hashes = {row["path"]: row["sha256"] for row in diag.collect_input_hashes(REPO_ROOT)}
    for row in committed["inputs"]:
        assert live_hashes[row["path"]] == row["sha256"], f"stale SHA-256 for {row['path']}"

    # Verify Unicode audit detects zero non-NFC / ZWJ / ZWNJ across committed datasets.
    ua = committed["script_and_fertility"]["unicode_audit"]
    assert all(v["non_nfc"] == 0 for v in ua.values())
    assert all(v["zwj_count"] == 0 for v in ua.values())
    assert all(v["zwnj_count"] == 0 for v in ua.values())


def test_mde_paired_mcnemar_never_exceeds_discordance() -> None:
    # A paired difference cannot exceed p_disc: 6 discordant of 200 has no 80%-power MDE.
    assert mde_paired_mcnemar(200, 0.03) is None
    val = mde_paired_mcnemar(200, 0.27)
    assert val is not None and val <= 0.27

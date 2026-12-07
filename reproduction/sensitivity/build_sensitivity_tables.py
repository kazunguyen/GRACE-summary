"""Build the two sensitivity tables of the paper from stored results (no model, no GPU).

S1  SUP-LR - B2 (H5.1) for the four SUP-LR fits: training set (full train / cleaned donor bank) x solver tolerance
    (1e-4 as registered / 1e-8). Source: the SUP-LR solver check run by Dũng on 02/12/2026
    (lave-vulnerability-detection, ext20-input-ablations/sup_lr_solver, copied unchanged).
S2  Step 6 (H5.2, repair/harm, H5.3) of the registered pipeline next to the rewritten Step 6 of the thesis
    (Graduation-Project Complementarity/, tag final-v4): SUP fit on the donor bank, thresholds selected on
    validation, B2 read at its locked threshold. Registered values come from the canonical-B2 rerun committed in
    this repository (STEP6_supervised_anchors/.../step6_lock_64fb2c99d904_rerun_canonical_b2_20261125) and the
    shared-threshold H5.2 evidence ([Official]-Paper/evidence/h52_shared_threshold.json).

Every input is checked against inputs/SHA256SUMS.txt (vendored files) or read from this repository. Outputs:
runs/reproduce/sensitivity/sensitivity_tables.md and sensitivity_tables.json.

    python reproduction/sensitivity/build_sensitivity_tables.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INPUTS = HERE / "inputs"
STEP6 = ROOT / "STEP6_supervised_anchors/runs/complementarity_step6/step6_lock_64fb2c99d904_rerun_canonical_b2_20261125"
H52_SHARED = ROOT / "[Official]-Paper/evidence/h52_shared_threshold.json"
PA1 = ROOT / "reproduction/evidence_20261130/pa1_canonical/contrasts.csv"
OUT = ROOT / "runs/reproduce/sensitivity"
DATASETS = ("devign", "reveal")
GRAD_TAG = "final-v4 (Graduation-Project commit cff656de88ca7622030d79048988dc08d1081d7c)"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_checked() -> dict[str, dict]:
    expected = {}
    for line in (INPUTS / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            expected[name.strip()] = digest
    data = {}
    for name, digest in expected.items():
        path = INPUTS / name
        got = sha256(path)
        if got != digest:
            raise SystemExit(f"SHA-256 mismatch for {name}: {got} != {digest}")
        data[name] = json.loads(path.read_text(encoding="utf-8"))
    return data


def ci(lo: float, hi: float) -> str:
    return f"[{lo:+.4f}; {hi:+.4f}]"


def s1_rows(solver: dict) -> list[dict]:
    rows = []
    for ds in DATASETS:
        for train in ("full", "donor"):
            for tol in ("0.0001", "1e-08"):
                r = solver["datasets"][ds][f"{train}|{tol}|file"]
                d = r["delta"]["MCC"]
                rows.append({"dataset": ds, "train": train, "n_train": r["n_train"], "tol": float(tol),
                             "tau": round(r["tau"], 2), "auroc_sup_lr": r["SUP_LR"]["AUROC"],
                             "delta_mcc": d["value"], "delta_mcc_ci95": d["ci95"],
                             "delta_auroc": r["delta"]["AUROC"]["value"],
                             "delta_auroc_ci95": r["delta"]["AUROC"]["ci95"],
                             "delta_mcc_verdict": r["delta_MCC_verdict"], "auroc_meets_0.68": r["AUROC_meets_0.68"]})
    return rows


def s2_rows(grad: dict) -> list[dict]:
    shared = {r["dataset"]: r for r in json.loads(H52_SHARED.read_text(encoding="utf-8"))["results"]}
    pa1 = {r["dataset"]: r for r in csv.DictReader(PA1.open(encoding="utf-8"))
           if r["arm_a"] == "P-PRE" and r["arm_b"] == "P-POST" and r["metric"] == "MCC" and r["partition"] == "full"}
    rows = []
    for ds in DATASETS:
        pr = pa1[ds]   # PA1 "delta" of the P-PRE/P-POST row = MCC(P-POST) - MCC(P-PRE), i.e. B2 added - not added
        reg = json.loads((STEP6 / ds / "complementarity_step6.json").read_text(encoding="utf-8"))
        h = reg["h3b_gate_vs_b2"]
        h53 = h["h5_3_registered_checks"]
        rnd = h53["benefit_minus_random_delta_balanced_accuracy_ci"]
        crit = h53["criteria"]
        reg_met = sum(bool(v) for v in crit.values()) if isinstance(crit, dict) else None
        rh = h["test_repair_harm_llm_by_class"]["total"]
        sh = shared[ds]["delta_mcc_ci95"]

        pq = grad["graduation_final-v4/pqve_b2.json"]["results"][ds]
        rr = grad["graduation_final-v4/repair_harm.json"]["results"][ds]["SUP-GATE"]
        rt = grad["graduation_final-v4/routing.json"]["results"][ds]["H5.3"]
        new_met = sum(bool(v) for v in rt["criteria"].values())
        rows += [
            {"dataset": ds, "item": "H5.2 dMCC (B2 scores added - not added), shared threshold",
             "registered": f"{sh['delta']:+.4f} {ci(sh['lo'], sh['hi'])}",
             "rewritten": f"{pq['sensitivity_shared_threshold']['delta_MCC']['value']:+.4f} "
                          f"{ci(*pq['sensitivity_shared_threshold']['delta_MCC']['ci95'])}"},
            {"dataset": ds, "item": "H5.2 dMCC, each model at its own threshold",
             "registered": f"{float(pr['delta']):+.4f} {ci(float(pr['ci95_lo']), float(pr['ci95_hi']))}",
             "rewritten": f"{pq['delta']['MCC']['value']:+.4f} {ci(*pq['delta']['MCC']['ci95'])}"},
            {"dataset": ds, "item": "B2 repairs / harms of the base classifier",
             "registered": f"{rh['repair']} / {rh['harm']} (gate at train-OOF threshold, B2 at 0.5)",
             "rewritten": f"{rr['repair_harm']['total']['repair']} / {rr['repair_harm']['total']['harm']} "
                          "(gate at validation threshold, B2 at its locked threshold)"},
            {"dataset": ds, "item": "H5.3 dBA(benefit - random), budget 10%",
             "registered": f"{rnd['delta']:+.4f} {ci(rnd['lo'], rnd['hi'])}",
             "rewritten": f"{rt['delta_BA_benefit_minus_random_at_10pct']:+.4f} {ci(*rt['ci95'])}"},
            {"dataset": ds, "item": "H5.3 criteria met",
             "registered": f"{reg_met}/{len(crit)}" if reg_met is not None else str(h53["all_routing_criteria_met"]),
             "rewritten": f"{new_met}/{len(rt['criteria'])}"},
        ]
    return rows


def main() -> int:
    data = load_checked()
    s1 = s1_rows(data["lave_sup_lr_solver/sup_lr_solver_check.json"])
    s2 = s2_rows(data)
    OUT.mkdir(parents=True, exist_ok=True)
    md = ["# Sensitivity tables (built from stored results)", "",
          "## S1. SUP-LR - B2 (H5.1) by training set and solver tolerance", "",
          "Delta = M(SUP-LR) - M(B2); SUP-LR at its validation MCC threshold, B2 at its locked threshold; paired "
          "cluster bootstrap, 5,000 draws, seed 20261117. Verdict: benefit if CI low > 0 and dMCC >= 0.15.", "",
          "| Dataset | Train set | n | tol | tau | AUROC(SUP-LR) | dAUROC [95% CI] | dMCC [95% CI] | dMCC verdict | AUROC >= 0.68 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in s1:
        md.append(f"| {r['dataset']} | {r['train']} | {r['n_train']} | {r['tol']:g} | {r['tau']:.2f} | "
                  f"{r['auroc_sup_lr']:.4f} | {r['delta_auroc']:+.4f} {ci(*r['delta_auroc_ci95'])} | "
                  f"{r['delta_mcc']:+.4f} {ci(*r['delta_mcc_ci95'])} | {r['delta_mcc_verdict']} | "
                  f"{'yes' if r['auroc_meets_0.68'] else 'no'} |")
    md += ["", "## S2. Step 6: registered pipeline vs. the rewritten thesis pipeline", "",
           f"Registered: canonical-B2 rerun of lock step6_lock_64fb2c99d904 (this repository). Rewritten: "
           f"Complementarity/ of {GRAD_TAG}, SUP fit on the donor bank. The rewritten pipeline was built after "
           "the test sets had been seen.", "",
           "| Dataset | Item | Registered pipeline | Rewritten (thesis) |", "|---|---|---|---|"]
    md += [f"| {r['dataset']} | {r['item']} | {r['registered']} | {r['rewritten']} |" for r in s2]
    (OUT / "sensitivity_tables.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (OUT / "sensitivity_tables.json").write_text(json.dumps(
        {"inputs_sha256": {k: sha256(INPUTS / k) for k in data}, "graduation_tag": GRAD_TAG,
         "S1": s1, "S2": s2}, indent=2) + "\n", encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())

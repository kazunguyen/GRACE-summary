"""Export the donor-bank SUP-LR scores from the Graduation-Project (LAVE step 1) in the PA1 anchor format.

Usage: python export_donor_sup_lr.py <graduation_project_root> <out_dir>

SUP-LR is column 1 (logit_semantic_lr) of LAVE/output/sup_predictions/<ds>/sup_<split>.npz, a logistic regression on
frozen CodeT5 embeddings fitted on the frozen donor bank (Graduation-Project commit 268cabb). The threshold is the
MCC-maximising cutoff on validation over 0.01..0.99 (ties: closest to 0.5, then smaller), the same rule as
evaluating/common.py::_threshold. Writes <out_dir>/<ds>/anchor_scores.csv, anchor_summary.json and a manifest with
the SHA-256 of every input. Test labels are not written.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import matthews_corrcoef, roc_auc_score


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    gp, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    labels = gp / "GRACE/output/frozen_inputs/inputs.parquet"
    manifest = {"source": "Graduation-Project LAVE step 1 (donor-bank SUP fit)", "inputs": {}, "datasets": {}}
    for ds in ("devign", "reveal"):
        d = gp / "LAVE/output/sup_predictions" / ds
        step1 = json.loads((d / "step1_manifest.json").read_text(encoding="utf-8"))["splits"]
        rows = []
        for split in ("validation", "test"):
            f = d / f"sup_{split}.npz"
            h = sha(f)
            if h != step1[split]["sha256"]:
                raise RuntimeError(f"{f} differs from step1_manifest")
            manifest["inputs"][f"LAVE/output/sup_predictions/{ds}/sup_{split}.npz"] = h
            with np.load(f, allow_pickle=False) as z:
                if str(z["feature_names"][0]) != "logit_semantic_lr":
                    raise ValueError("column 1 is not logit_semantic_lr")
                ids, x = z["ids"].astype(str), z["X"][:, 0].astype(np.float64)
            s = 1.0 / (1.0 + np.exp(-x))
            rows.append(pd.DataFrame({"id": ids, "dataset": ds, "split": split, "arm": "SUP-LR", "seed": 42, "score": s}))
        df = pd.concat(rows, ignore_index=True)
        val = df[df.split == "validation"]
        y = pd.read_parquet(labels, columns=["id", "dataset", "split", "target_label"],
                            filters=[("split", "==", "validation"), ("dataset", "==", ds)]).set_index("id").loc[val.id, "target_label"].to_numpy(int)
        p = val.score.to_numpy()
        ts = np.round(np.arange(0.01, 1, 0.01), 2)
        tau = float(max(ts, key=lambda t: (matthews_corrcoef(y, p >= t), -abs(t - 0.5), -t)))
        (out / ds).mkdir(parents=True, exist_ok=True)
        df.to_csv(out / ds / "anchor_scores.csv", index=False, float_format="%.9g", lineterminator="\n")
        summary = [{"arm": "SUP-LR", "seed": 42, "tau": tau,
                    "mcc_val_at_tau": float(matthews_corrcoef(y, p >= tau)), "auroc_val": float(roc_auc_score(y, p))}]
        (out / ds / "anchor_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        manifest["datasets"][ds] = {**summary[0], "n_validation": int(len(val)), "n_test": int((df.split == "test").sum())}
    manifest["inputs"]["GRACE/output/frozen_inputs/inputs.parquet"] = sha(labels)
    (out / "export_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest["datasets"], indent=2))


if __name__ == "__main__":
    main()

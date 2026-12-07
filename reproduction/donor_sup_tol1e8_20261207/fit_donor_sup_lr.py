"""Fit the donor-bank SUP-LR anchor and write its scores in the PA1 anchor format (no GPU).

Usage:
    python fit_donor_sup_lr.py --bundle <GRACE_B2_vector_embedding_bundle dir> --labels <inputs.parquet> \
        --tol 1e-8 --out <out_dir>

SUP-LR = StandardScaler + LogisticRegression(C=1, lbfgs, L2, no class weight, tol, max_iter=100000,
random_state=42) on the frozen CodeT5-base (02cd2d3) masked-mean vectors, fitted on the train rows with
keep_in_bank = true (cleaned donor bank: Devign 21,691, ReVeal 17,636) in train-manifest order. This is the fit of
lave-vulnerability-detection ext20-input-ablations/sup_lr_solver/sup_lr_solver_check.py; tol 1e-8 is the converged
fit named in the OSF amendment, tol 1e-4 reproduces reproduction/donor_sup_20261201 (LAVE step 1, tol 1e-4).

Inputs, from Dũng's GRACE_B2_vector_embedding_bundle.zip (SHA-256 9564df7c…):
    code_t5/<ds>/<split>/vectors.npy + manifest.json     CodeT5 vectors with (id, code_sha256) per row
    donor_bank/freeze_evidence/<ds>/train_manifest.jsonl  keep_in_bank flag and code_sha256 of each train row
and the frozen inputs.parquet (validation/test IDs, validation labels for the threshold, test labels for Table A).

Threshold: MCC maximiser on validation over 0.01..0.99, ties closest to 0.5 then smaller (as export_donor_sup_lr.py).
Writes <out>/<ds>/anchor_scores.csv (no labels), anchor_summary.json, <out>/fit_manifest.json (SHA-256 of every
input, solver diagnostics) and <out>/sup_lr_table_a.json (test AUROC, AUPRC, MCC at tau, F1 at 0.5).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, matthews_corrcoef, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATASETS = ("devign", "reveal")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_vectors(bundle: Path, ds: str, split: str, inputs: dict) -> tuple[np.ndarray, list[str], list[str]]:
    d = bundle / "code_t5" / ds / split
    for f in ("vectors.npy", "manifest.json"):
        inputs[f"code_t5/{ds}/{split}/{f}"] = sha(d / f)
    m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    X = np.load(d / "vectors.npy", allow_pickle=False)
    if X.shape[0] != len(m["rows"]):
        raise ValueError(f"{d}: {X.shape[0]} vectors for {len(m['rows'])} manifest rows")
    return X, [str(r["id"]) for r in m["rows"]], [r["code_sha256"] for r in m["rows"]]


def threshold(y: np.ndarray, p: np.ndarray) -> float:
    ts = np.round(np.arange(0.01, 1, 0.01), 2)
    return float(max(ts, key=lambda t: (matthews_corrcoef(y, p >= t), -abs(t - 0.5), -t)))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bundle", type=Path, required=True)
    ap.add_argument("--labels", type=Path, required=True)
    ap.add_argument("--tol", type=float, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    inputs = {"inputs.parquet": sha(a.labels)}
    manifest = {"fit": f"StandardScaler + LogisticRegression(C=1, lbfgs, l2, tol={a.tol:g}, max_iter=100000, "
                       "random_state=42), donor bank, train-manifest order",
                "environment": {"python": platform.python_version(), "numpy": np.__version__,
                                "scikit-learn": sklearn.__version__, "platform": platform.platform(),
                                "processor": platform.processor()},
                "inputs": inputs, "datasets": {}}
    table_a = {"arm": f"SUP-LR (donor-bank fit, tol {a.tol:g})", "seed": 42, "split": "test", "metrics": {}}
    lab = pd.read_parquet(a.labels, columns=["id", "dataset", "split", "target_label"])
    for ds in DATASETS:
        fe = a.bundle / "donor_bank/freeze_evidence" / ds / "train_manifest.jsonl"
        inputs[f"donor_bank/freeze_evidence/{ds}/train_manifest.jsonl"] = sha(fe)
        train = [json.loads(x) for x in fe.read_text(encoding="utf-8").splitlines() if x.strip()]
        Xtr_all, tr_ids, tr_sha = load_vectors(a.bundle, ds, "train", inputs)
        pos = {i: k for k, i in enumerate(tr_ids)}
        keep = [r for r in train if r["keep_in_bank"]]
        rows = [pos[str(r["id"])] for r in keep]
        if any(tr_sha[k] != r["code_sha256"] for k, r in zip(rows, keep)):
            raise ValueError(f"{ds}: code_sha256 of a donor row differs between vectors and train manifest")
        Xtr, ytr = Xtr_all[rows].astype(np.float32), np.array([int(r["label"]) for r in keep])
        model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, tol=a.tol, max_iter=100000, random_state=42))
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always", ConvergenceWarning)
            t0 = time.time()
            model.fit(Xtr, ytr)
        diag = {"n_train": len(rows), "train_positives": int(ytr.sum()), "n_iter": int(model.steps[-1][1].n_iter_[0]),
                "converged": not any(issubclass(x.category, ConvergenceWarning) for x in w),
                "fit_seconds": round(time.time() - t0, 1)}
        frames, scores = [], {}
        for split in ("validation", "test"):
            X, ids, _ = load_vectors(a.bundle, ds, split, inputs)
            want = lab[(lab.dataset == ds) & (lab.split == split)].set_index("id")["target_label"]
            p_all = dict(zip(ids, model.predict_proba(X.astype(np.float32))[:, 1]))
            missing = [i for i in want.index if i not in p_all]
            if missing:
                raise ValueError(f"{ds}/{split}: {len(missing)} IDs without a vector, e.g. {missing[:3]}")
            sid = sorted(want.index, key=lambda s: int(s.rsplit(":", 1)[1]))
            p = np.array([p_all[i] for i in sid], dtype=np.float64)
            scores[split] = (np.array(want.loc[sid].to_numpy(), int), p)
            frames.append(pd.DataFrame({"id": sid, "dataset": ds, "split": split, "arm": "SUP-LR", "seed": 42,
                                        "score": p}))
        yv, pv = scores["validation"]
        tau = threshold(yv, pv)
        (a.out / ds).mkdir(parents=True, exist_ok=True)
        pd.concat(frames, ignore_index=True).to_csv(a.out / ds / "anchor_scores.csv", index=False,
                                                    float_format="%.9g", lineterminator="\n")
        summary = [{"arm": "SUP-LR", "seed": 42, "tau": tau, "mcc_val_at_tau": float(matthews_corrcoef(yv, pv >= tau)),
                    "auroc_val": float(roc_auc_score(yv, pv))}]
        (a.out / ds / "anchor_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        manifest["datasets"][ds] = {**summary[0], **diag, "n_validation": len(yv), "n_test": len(scores["test"][0])}
        yt, pt = scores["test"]
        table_a["metrics"][ds] = {"n": len(yt), "auroc": float(roc_auc_score(yt, pt)),
                                  "auprc": float(average_precision_score(yt, pt)), "tau": tau,
                                  "mcc_at_tau": float(matthews_corrcoef(yt, pt >= tau)),
                                  "f1_at_0_5": float(f1_score(yt, pt >= 0.5))}
        print(ds, json.dumps(manifest["datasets"][ds]), json.dumps(table_a["metrics"][ds]), flush=True)
    (a.out / "fit_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (a.out / "sup_lr_table_a.json").write_text(json.dumps(table_a, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

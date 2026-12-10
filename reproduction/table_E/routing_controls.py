"""Reconstruct the canonical benefit router, validate its decisions and compare ALL-0 on the same selected IDs."""
import argparse
import csv
import hashlib
import json
import math
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from build_tables import HERE, SETS, read_pinned


def positive_negative_rates(y, baseline, candidate, groups):
    # Each column is a group contribution to the complete test contingency table.
    _, idx = np.unique(groups, return_inverse=True)
    counts = np.vstack([np.bincount(idx, weights=w) for w in (
        y == 1, y == 0, (y == 1) * (candidate - baseline), (y == 0) * (baseline - candidate)
    )])
    N = counts.shape[1]
    rng = np.random.default_rng(20261117)
    values = []
    for _ in range(5000):
        take = rng.integers(0, N, size=N)
        p, n, d_tp, d_tn = counts[:, take].sum(axis=1)
        if p and n:
            values.append(0.5 * (d_tp/p + d_tn/n))
    return np.percentile(values, [2.5, 97.5])


def ba(y, pred):
    return float(((pred[y == 1] == 1).mean() + (pred[y == 0] == 0).mean()) / 2)


def checked_input_paths(repo):
    refs = json.loads((HERE / "routing_inputs.lock.json").read_text(encoding="utf-8"))
    paths = {}
    for ref in refs:
        path = repo / ref["path"]
        data = path.read_bytes()
        if path.suffix == ".csv":
            data = data.replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != ref["sha256"]:
            raise ValueError(f"Archived input hash mismatch: {path}")
        paths[path.parent.name, path.name] = path
    return paths


def inputs(paths, ds, split):
    with paths[ds, f"joined_{split}.csv"].open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = [r["id"] for r in rows]
    with np.load(paths[ds, f"xpre_{split}.npz"], allow_pickle=False) as part:
        idlist = part["ids"].astype(str).tolist()
        index = {rid: j for j, rid in enumerate(idlist)}
        if len(index) != len(idlist) or len(ids) != len(set(ids)) or set(index) != set(ids):
            raise ValueError(f"ID coverage mismatch: {ds} {split}")
        X = np.asarray(part["X"], dtype=float)[[index[i] for i in ids]]
    def column(key, dtype):
        return np.array([r[key] for r in rows], dtype=dtype)
    return ids, X, column("y", int), column("p_gate", float), column("s_llm", float), column("valid", int).astype(bool), column("group", str)


def run_repo(repo):
    sources = read_pinned()
    paths = checked_input_paths(repo)
    output = []
    for ds in SETS:
        reference = sources[f"step6_{ds}.json"]["h3b_gate_vs_b2"]
        tau = reference["tau"]
        _, Xv, yv, pv, sv, validv, _ = inputs(paths, ds, "validation")
        ids, Xt, y, pt, st, valid, group = inputs(paths, ds, "test")
        h, g = (pv >= tau).astype(int), (sv >= 0.5).astype(int)
        gain = ((h != yv) & (g == yv)).astype(float) - ((h == yv) & (g != yv)).astype(float)
        model = make_pipeline(StandardScaler(), Ridge(alpha=10.0)).fit(Xv[validv], gain[validv])
        ties = np.array([int(hashlib.sha256(i.encode()).hexdigest()[:8], 16) for i in ids], dtype=np.uint64)
        order = np.lexsort((ties, -model.predict(Xt)))
        gate = (pt >= tau).astype(int)
        pred_b2 = (st >= 0.5).astype(int)
        if not math.isclose(ba(y, gate), reference["test_baseline"]["metrics"]["balanced_accuracy"], abs_tol=1e-12):
            raise ValueError("q=0 mismatch: " + ds)
        for q in (0.0, 0.05, 0.10, 0.25):
            k = int(math.ceil(q * len(y)))
            selected = order[:k]
            # At most one query per selected ID. Invalid B2 uses the original gate.
            pred = gate.copy()
            use_b2 = selected[valid[selected]]
            pred[use_b2] = pred_b2[use_b2]
            zero = gate.copy()
            zero[selected] = 0  # ALL-0 has a valid answer on every selected ID.
            benefit = ba(y, pred)
            if q:
                expected = reference["routing_test"][f"q={q:.2f}"]["benefit"]
                actual = {"TP": int(((pred == 1) & (y == 1)).sum()), "FP": int(((pred == 1) & (y == 0)).sum()),
                          "TN": int(((pred == 0) & (y == 0)).sum()), "FN": int(((pred == 0) & (y == 1)).sum())}
                repair = int(((gate != y) & (pred == y)).sum())
                harm = int(((gate == y) & (pred != y)).sum())
                if (k != expected["requested_queries"] or any(actual[key] != expected["metrics"][key] for key in actual)
                        or (repair, harm) != (expected["repair_harm"]["repair"], expected["repair_harm"]["harm"])):
                    raise ValueError(f"Historical result mismatch: {ds} q={q:.2f}")
            ci = positive_negative_rates(y, zero, pred, group) if q else [0.0, 0.0]
            output.append(dict(dataset=SETS[ds], q=q, selected=k, gate_BA=ba(y, gate), benefit_B2_BA=benefit,
                               benefit_ALL0_BA=ba(y, zero), B2_minus_ALL0_BA=benefit-ba(y, zero),
                               lo95=ci[0], hi95=ci[1],
                               selected_ids_sha256=hashlib.sha256("\n".join(ids[i] for i in selected).encode()).hexdigest()))
    return output


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, help="Use files from your GRACE-summary checkout, or omit to use the bundled inputs")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.repo:
        rows = run_repo(args.repo)
    else:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            expected = json.loads((HERE / "routing_inputs.lock.json").read_text(encoding="utf-8"))
            with zipfile.ZipFile(HERE / "sources" / "routing_inputs.zip") as file:
                for src in expected:
                    dest = (root / src["path"]).resolve()
                    if not dest.is_relative_to(root):
                        raise ValueError("Unsafe path in routing lock")
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(file.read(src["path"]))
            rows = run_repo(root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as stream:
        write = csv.DictWriter(stream, list(rows[0]))
        write.writeheader()
        write.writerows(rows)
    print(f"Canonical gate and six budget checks passed; results: {args.out}")

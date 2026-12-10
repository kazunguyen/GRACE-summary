"""Verify all paired Table E CIs from ID-level scores, test labels and commit/file IDs."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np

from build_tables import HERE, SETS, read_pinned, rows_for_penalty

COLS = ["full1", "full10", "pqve", "abl1", "abl10"]
ARCHIVE = HERE / "sources" / "test_scores_and_groups.csv.gz"


def indexed(rows):
    data = {}
    for row in rows:
        if row["id"] in data:
            raise ValueError("Duplicate ID: " + row["id"])
        data[row["id"]] = row
    return data


def git_csv(root, ref):
    raw = (root / ref["path"]).read_bytes()
    for data in (raw, raw.replace(b"\r\n", b"\n")):
        if hashlib.sha1(b"blob " + str(len(data)).encode() + b"\x00" + data).hexdigest() == ref["git_blob"]:
            return csv.DictReader(io.StringIO(data.decode("utf-8")))
    raise ValueError("Unexpected git blob: " + ref["path"])


def prepare(lave, grace, out):
    full_labels = {}
    for ref in json.loads((HERE / "routing_inputs.lock.json").read_text(encoding="utf-8")):
        if not ref["path"].endswith("/joined_test.csv"):
            continue
        dataset = Path(ref["path"]).parent.name
        labels = indexed(git_csv(grace, ref))
        if set(labels) & set(full_labels):
            raise ValueError("ID shared between datasets")
        full_labels.update({i: dict(id=i, dataset=dataset, y=r["y"], group=r["group"]) for i, r in labels.items()})
    paired = list(zip(COLS, ("P_post", "P_post", "P_pre", "ABL_no_interaction_products", "ABL_no_interaction_products")))
    for ref, (col, original) in zip(json.loads((HERE / "model_scores.lock.json").read_text(encoding="utf-8")), paired, strict=True):
        scores = indexed(git_csv(lave, ref))
        if scores.keys() != full_labels.keys():
            raise ValueError("Label and score coverage differ in " + ref["path"])
        for rid, row in scores.items():
            if row["dataset"] != full_labels[rid]["dataset"]:
                raise ValueError("Dataset mismatch: " + rid)
            full_labels[rid][col] = row[original]
    buff = io.StringIO(newline="")
    writer = csv.DictWriter(buff, ["id", "dataset", "y", "group", *COLS], lineterminator="\n")
    writer.writeheader()
    writer.writerows(full_labels[i] for i in sorted(full_labels))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
            gz.write(buff.getvalue().encode())


def weighted_metrics(y, score, tau):
    # Coalesce tied scores before integrating precision/recall or ranking positives vs negatives.
    unique, inverse = np.unique(score, return_inverse=True)
    pos_bin, neg_bin = inverse[y == 1], inverse[y == 0]
    def calculate(w):
        pos = np.bincount(pos_bin, weights=w[y == 1], minlength=len(unique))
        neg = np.bincount(neg_bin, weights=w[y == 0], minlength=len(unique))
        p, n = pos.sum(), neg.sum()
        if not p or not n:
            return None
        auc = np.dot(pos, neg.cumsum() - neg * 0.5) / (p*n)
        high_pos = pos[::-1].cumsum()
        high_count = (pos+neg)[::-1].cumsum()
        precision = np.divide(high_pos, high_count, out=np.zeros_like(high_pos), where=(high_count != 0))
        ap = np.dot(pos[::-1], precision) / p
        positive = unique >= tau
        tp, fp = pos[positive].sum(), neg[positive].sum()
        denominator = np.sqrt((tp+fp)*(p+n-tp-fp)*p*n)
        mcc = (n*tp - p*fp) / denominator if denominator else 0.
        return np.array([auc, ap, mcc])
    return calculate


def verify(data, out):
    if data.resolve() == ARCHIVE.resolve():
        expected = ARCHIVE.with_name("test_scores_and_groups.sha256").read_text().split()[0]
        if hashlib.sha256(data.read_bytes()).hexdigest() != expected:
            raise ValueError("Observation archive checksum mismatch")
    with gzip.open(data, "rt", encoding="utf-8", newline="") as f:
        all_rows = indexed(csv.DictReader(f))
    if len(all_rows) != 5006:
        raise ValueError("Expected exactly 5,006 unique scored IDs")
    source = read_pinned()
    results = []
    for penalty in ("pen1", "pen10"):
        ref = list(rows_for_penalty(source, penalty))
        for ds, pretty in SETS.items():
            rows = sorted((r for r in all_rows.values() if r["dataset"] == ds), key=lambda r: r["id"])
            y = np.array([int(r["y"]) for r in rows], dtype=np.int8)
            groups, idx = np.unique([r["group"] for r in rows], return_inverse=True)
            def select(contrast, metric):
                return next(r for r in ref if (r["dataset"], r["contrast"], r["metric"]) == (pretty, contrast, metric))
            taus = [select("149 − 34","MCC")["tau_a"], select("149 − 47","MCC")["tau_b"], select("149 − 34","MCC")["tau_b"]]
            suf = penalty[3:]
            calculators = [weighted_metrics(y, np.array([float(r[key]) for r in rows]), tau)
                           for key, tau in zip(("full"+suf, "abl"+suf, "pqve"), taus)]
            point = np.array([fn(np.ones(len(y))) for fn in calculators])
            rng = np.random.default_rng(20261117)
            draws = []
            for _ in range(5000):
                weights = np.bincount(rng.integers(0,len(groups),len(groups)), minlength=len(groups))[idx]
                if weights[y==1].sum() and weights[y==0].sum():
                    draws.append([fn(weights) for fn in calculators])
            if len(draws) != 5000:
                raise ValueError("Unexpected degenerate draw count")
            draws = np.array(draws)
            for a, b, name in [(0,2,"149 − 34"),(0,1,"149 − 47"),(1,2,"47 − 34")]:
                delta = point[a]-point[b]
                lo, hi = np.percentile(draws[:,a]-draws[:,b], [2.5,97.5], axis=0)
                for j, m in enumerate(("AUROC","AP","MCC")):
                    item = select(name, m)
                    expected = [item[k] for k in ("delta","ci_lo","ci_hi")]
                    actual = np.array([delta[j],lo[j],hi[j]])
                    err = float(np.max(np.abs(expected-actual)))
                    results.append(dict(penalty=penalty,dataset=pretty,contrast=name,metric=m,
                                        delta=actual[0],lo95=actual[1],hi95=actual[2],max_abs_error=err))
            print(f"{penalty} {pretty}: {len(rows)} IDs, {len(groups)} groups, {len(draws)} draws", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    worst = max(r["max_abs_error"] for r in results)
    print(f"Maximum absolute difference from published JSON values: {worst:.8g}")
    if worst > 1e-8:
        raise ValueError(f"Check group coding, score precision and data: error {worst:g} > 1e-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    commands = ap.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare", help="Build scored test CSV from two verified checkouts")
    prep.add_argument("--lave", type=Path, required=True)
    prep.add_argument("--grace", type=Path, required=True)
    prep.add_argument("--out", type=Path, required=True)
    check = commands.add_parser("verify", help="Compute Table E from scored observations and compare with all recorded CIs")
    check.add_argument("--input", type=Path, default=ARCHIVE)
    check.add_argument("--out", type=Path, default=HERE / "ready" / "computed_table_E.csv")
    args = ap.parse_args()
    if args.command == "prepare":
        prepare(args.lave, args.grace, args.out)
    else:
        verify(args.input, args.out)

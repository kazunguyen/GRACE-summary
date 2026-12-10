"""Rebuild bilingual Table E and descriptive Step 6 tables from pinned result files."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETS = {"devign": "Devign", "reveal": "ReVeal"}
CONTRASTS = (
    ("149 − 34", "model_comparison/lave_vs_pqve", "P_post", "P_pre"),
    ("149 − 47", "lave_vs_no_interactions", "P_post", "ABL_no_interaction_products"),
    ("47 − 34", "no_interactions_vs_pqve", "ABL_no_interaction_products", "P_pre"),
)
METRICS = ("AUROC", "AP", "MCC")


def read_pinned():
    sources = {}
    for ref in json.loads((HERE / "sources.lock.json").read_text(encoding="utf-8")):
        data = (HERE / "sources" / ref["name"]).read_bytes()
        git_blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\x00" + data).hexdigest()
        if hashlib.sha256(data).hexdigest() != ref["sha256"] or git_blob != ref["git_blob"]:
            raise ValueError("Source hash mismatch: " + ref["name"])
        sources[ref["name"]] = json.loads(data)
    return sources


def rows_for_penalty(sources, penalty):
    full, ablation = [sources[f"{prefix}_results_{penalty}.json"] for prefix in ("evaluating", "LAVE_Ablations")]
    for field in ("bootstrap", "step7_predictions_sha256", "pqve_predictions_sha256", "delta_definition"):
        if full[field] != ablation[field]:
            raise ValueError("Mismatched evidence: " + field)
    if full["configuration"] != penalty or ablation["configuration"] != penalty:
        raise ValueError("Penalty mismatch")
    if full["bootstrap"]["seed"] != 20261117 or full["bootstrap"]["draws"] != 5000:
        raise ValueError("Bootstrap mismatch")
    records = {r["id"]: r for r in full["evaluations"] + ablation["evaluations"]}
    for contrast, key, model_a, model_b in CONTRASTS:
        item = records[key]
        if (item["A"], item["B"]) != (model_a, model_b):
            raise ValueError("Direction mismatch: " + key)
        for ds, pretty_ds in SETS.items():
            both = item["datasets"][ds]
            expected = (2732, 2068) if ds == "devign" else (2274, 646)
            if (both["n"], both["groups"]) != expected or both["valid_bootstrap_draws"] != 5000:
                raise ValueError("Incomplete data: " + ds)
            for metric in METRICS:
                a, b = both["A_metrics"][metric], both["B_metrics"][metric]
                delta = both["delta"][metric]
                lo, hi = delta["ci95"]
                if not math.isclose(a-b, delta["value"], abs_tol=1e-12) or not lo <= hi:
                    raise ValueError("Invalid contrast: " + key)
                yield dict(penalty=penalty, dataset=pretty_ds, contrast=contrast, metric=metric,
                           n=both["n"], clusters=both["groups"], tau_a=both["tau"]["A"], tau_b=both["tau"]["B"],
                           metric_a=a, metric_b=b, delta=delta["value"], ci_lo=lo, ci_hi=hi)


def fmt(x, vi=False):
    return f"{x:+.4f}".replace(".", "," if vi else ".")


def table_e(rows, vi, penalty):
    name = ("Bảng E" if vi else "Table E") + ("-S" if penalty == "pen10" else "")
    text = [f"### {name} ({penalty})", ""]
    text.append(("Chênh lệch giữa các mô hình và khoảng tin cậy 95%. "
                 "MCC dùng ngưỡng riêng của từng mô hình, chọn trên validation. "
                 "Bootstrap ghép cặp 5.000 lần theo commit trên Devign và theo tệp trên ReVeal. "
                 "149 là LAVE đầy đủ, 47 là LAVE bỏ các đặc trưng tương tác, 34 là PQVE.") if vi else
                ("Model differences with 95% confidence intervals. MCC uses a separate validation-selected "
                 "cutoff for each model. Paired bootstrap intervals use 5,000 draws over commits on Devign "
                 "and source files on ReVeal. 149 denotes full LAVE, 47 denotes LAVE without interaction "
                 "features, and 34 denotes PQVE."))
    text.extend(["", "| " + ("Dữ liệu | So sánh" if vi else "Dataset | Contrast") + " | ΔAUROC | ΔAP | ΔMCC |",
                 "|---|---|---:|---:|---:|"])
    for contrast, *_ in CONTRASTS:
        for ds in SETS.values():
            cells = []
            for metric in METRICS:
                r, = [r for r in rows if (r["dataset"], r["contrast"], r["metric"]) == (ds, contrast, metric)]
                sep = " … " if vi else ", "
                cells.append(f'{fmt(r["delta"], vi)} [{fmt(r["ci_lo"], vi)}{sep}{fmt(r["ci_hi"], vi)}]')
            text.append("| " + " | ".join([ds, contrast] + cells) + " |")
    return "\n".join(text) + "\n"


def generate(out):
    sources = read_pinned()
    complete = []
    for penalty in ("pen1", "pen10"):
        rows = list(rows_for_penalty(sources, penalty))
        complete.extend(rows)
        for vi in (True, False):
            md = table_e(rows, vi, penalty)
            (out / f'table_E_{penalty}_{"vi" if vi else "en"}.md').write_text(md, encoding="utf-8")
    with (out / "table_E_full_precision.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(complete[0]))
        writer.writeheader()
        writer.writerows(complete)
    detail = []
    for ds, label in SETS.items():
        report = sources["step6_" + ds + ".json"]
        table_d, = [r for r in sources["h52_shared_threshold.json"]["results"] if r["dataset"] == ds]
        detail.append(dict(dataset=label, shared_threshold=table_d["tau_shared"],
                           shared_delta_MCC=table_d["delta_mcc_ci95"], delta_AUROC=report["p_pre_vs_p_post"]["test"]["delta_auroc_post_minus_pre_ci"],
                           own_threshold_delta_MCC=report["p_pre_vs_p_post"]["test"]["delta_mcc_post_minus_pre_ci"],
                           q0_gate_BA=report["h3b_gate_vs_b2"]["test_baseline"]["metrics"]["balanced_accuracy"],
                           all0_full=report["h3b_gate_vs_b2"]["test_reference_experts"]["ALL-0"]["total"]))
    (out / "step6_checked.json").write_text(json.dumps(detail, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "ready")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    generate(args.out)
    print(f"36 estimates verified and written to {args.out}")

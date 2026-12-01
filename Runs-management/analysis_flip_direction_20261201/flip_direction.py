"""Direction of prediction changes when the demonstration label is flipped (B2 vs B2-flip).

Exploratory, post hoc analysis (added 2026-12-01). Inputs:
  * test records named in runs/final/<ds>/test/<arm>/42/import_manifest.json
    (B1, B2, B2-flip, B2-rep, B2-nolabel, B2-labelonly; seed 42), in git,
  * demonstration labels and code from the frozen specs data/specs/<ds>_test_15arms.jsonl.
    These files are NOT in git (about 0.5 GB each); their SHA-256 is checked against
    11_Arm_B1H2_Evidence/kaggle_b1h2_test_20261106/delivery_manifest.json (test_specs_sha256),
and, in git,
  * cluster ids from runs/final/groups.csv (commit_id for Devign, file_hash for ReVeal),
  * the locked B2 cutoff from configs/thresholds.prereg.json (B2-flip and B2-rep inherit it).
No model is called and no threshold is tuned.

Usage (from the repository root):
    python Runs-management/analysis_flip_direction_20261201/flip_direction.py
"""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "results"
DATASETS = ("devign", "reveal")
ARMS = ("B1", "B2", "B2-flip", "B2-rep", "B2-nolabel", "B2-labelonly")
SEED = 20261117
B = 5000
REGISTRATION_UTC = "2026-11-03T16:13:00"  # OSF registration, 23:13 Asia/Bangkok
SIM_BINS = [(0.0, 0.5), (0.5, 0.8), (0.8, 0.95), (0.95, 1.0001)]
SPEC_SHA256 = {  # from 11_Arm_B1H2_Evidence/kaggle_b1h2_test_20261106/delivery_manifest.json
    "devign": "d50f9742505cd29af343c5c59d12c648c408c67d874d968e80c606260757703e",
    "reveal": "5387b5f3a1865766982e0e4c8f935834acf3c2726a531ac966f3d65d1d85233c",
}


def sha_variants(raw: bytes) -> set[str]:
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(x).hexdigest() for x in (raw, lf, lf.replace(b"\n", b"\r\n"))}


def load_arm(ds: str, arm: str) -> tuple[dict, dict]:
    man_path = ROOT / "runs" / "final" / ds / "test" / arm / "42" / "import_manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    rows = {}
    for src in man["sources"]:
        p = ROOT / src.replace("\\", "/")
        raw = p.read_bytes()
        if man["sources_sha256"][src] not in sha_variants(raw):
            raise SystemExit(f"hash mismatch: {p}")
        for line in raw.decode("utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows[r["id"]] = r
    if len(rows) != man["n"]:
        raise SystemExit(f"{ds}/{arm}: {len(rows)} rows, manifest says {man['n']}")
    return rows, {"manifest": str(man_path.relative_to(ROOT)).replace("\\", "/"),
                  "sources_sha256": man["sources_sha256"]}


def parse_list(v):
    if isinstance(v, list):
        return v
    try:
        return json.loads(v)
    except Exception:
        return ast.literal_eval(v)


def tokens(code: str) -> set[str]:
    return set(re.findall(r"[A-Za-z_]\w*|\d+|\S", code))


def jaccard(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    return len(ta & tb) / len(ta | tb) if ta | tb else 0.0


def logit(p: float) -> float:
    p = min(max(p, 1e-12), 1 - 1e-12)
    return math.log(p / (1 - p))


def cluster_boot(groups: np.ndarray, stats: dict, rng: np.random.Generator) -> dict:
    uniq, inv = np.unique(groups, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    bounds = np.searchsorted(inv[order], np.arange(len(uniq) + 1))
    idx_by = [order[bounds[k]:bounds[k + 1]] for k in range(len(uniq))]
    draws = {k: [] for k in stats}
    for _ in range(B):
        pick = rng.integers(0, len(uniq), len(uniq))
        idx = np.concatenate([idx_by[k] for k in pick])
        for k, f in stats.items():
            draws[k].append(f(idx))
    out = {}
    for k, f in stats.items():
        v = np.array(draws[k], dtype=float)
        v = v[~np.isnan(v)]
        lo, hi = np.percentile(v, [2.5, 97.5])
        out[k] = {"estimate": f(np.arange(len(groups))), "ci95": [float(lo), float(hi)]}
    return out


def build_rows(ds: str, tau: float, groups: dict) -> tuple[list[dict], dict]:
    arms, prov = {}, {}
    for a in ARMS:
        arms[a], prov[a] = load_arm(ds, a)
    spec = {}
    spec_raw = (ROOT / "data" / "specs" / f"{ds}_test_15arms.jsonl").read_bytes()
    if SPEC_SHA256[ds] not in sha_variants(spec_raw):
        raise SystemExit(f"spec hash mismatch: {ds}")
    prov["spec_sha256"] = SPEC_SHA256[ds]
    for line in spec_raw.decode("utf-8").splitlines():
        r = json.loads(line)
        spec[r["id"]] = r
    ids = sorted(spec)
    for a in ARMS:
        assert set(arms[a]) == set(ids), (ds, a)
    rows = []
    for i in ids:
        sp = spec[i]
        demos = parse_list(sp["demonstrations"])
        assert len(demos) == 1, i
        d = demos[0]
        for a in ("B2", "B2-flip"):  # B2-rep and B2-nolabel records do not store demo_ids
            assert parse_list(arms[a][i]["demo_ids"]) == [d["function_uid"]], (i, a)
        assert arms["B2-rep"][i]["prompt_sha256"] == arms["B2"][i]["prompt_sha256"], i
        y = int(sp["label"])
        for a in ARMS:
            assert int(arms[a][i]["label"]) == y, (i, a)
        s = {a: float(arms[a][i]["s"]) for a in ARMS}
        d0 = int(d["target"])
        sign = 1 if d0 == 1 else -1  # +1 when B2 shows "Vulnerable"
        rows.append({
            "id": i, "group": groups[i], "y": y,
            "demo_uid": d["function_uid"], "demo_label_true": d0, "demo_label_shown_flip": 1 - d0,
            "s_b1": s["B1"], "s_b2": s["B2"], "s_flip": s["B2-flip"], "s_rep": s["B2-rep"],
            "s_nolabel": s["B2-nolabel"], "s_labelonly": s["B2-labelonly"],
            "pred_b2": int(s["B2"] >= tau), "pred_flip": int(s["B2-flip"] >= tau), "pred_rep": int(s["B2-rep"] >= tau),
            # E: logit(s | shown Vulnerable) - logit(s | shown Non-vulnerable); > 0 means the model follows the shown label
            "E_flip_pair": sign * (logit(s["B2"]) - logit(s["B2-flip"])),
            # pull of the shown label relative to the same demo shown without a label; > 0 = toward shown label
            "pull_b2_vs_nolabel": sign * (logit(s["B2"]) - logit(s["B2-nolabel"])),
            "pull_flip_vs_nolabel": -sign * (logit(s["B2-flip"]) - logit(s["B2-nolabel"])),
            # label sentence without code, relative to graph-only B1
            "pull_labelonly_vs_b1": sign * (logit(s["B2-labelonly"]) - logit(s["B1"])),
            "sim": jaccard(sp["query_code"], d["func"]),
            "flip_before_registration": int(arms["B2-flip"][i]["timestamp"][:19] < REGISTRATION_UTC),
        })
    return rows, prov


def summarise(rows: list[dict], tau: float, rng: np.random.Generator) -> dict:
    col = lambda k: np.array([r[k] for r in rows])
    y, d0, p2, pf, pr = col("y"), col("demo_label_true"), col("pred_b2"), col("pred_flip"), col("pred_rep")
    E, pb2, pfl, plo, sim, g = (col("E_flip_pair"), col("pull_b2_vs_nolabel"), col("pull_flip_vs_nolabel"),
                                col("pull_labelonly_vs_b1"), col("sim"), col("group"))
    ch = p2 != pf
    shown_flip = 1 - d0

    def share_away(idx):
        c = idx[ch[idx]]
        return float(np.mean(pf[c] == d0[c])) if len(c) else float("nan")

    stats = {
        "share_of_changes_away_from_shown_label": share_away,
        "follow_rate_b2": lambda i: float(np.mean(p2[i] == d0[i])),
        "follow_rate_flip": lambda i: float(np.mean(pf[i] == shown_flip[i])),
        "E_mean": lambda i: float(np.mean(E[i])),
        "E_negative_share": lambda i: float(np.mean(E[i] < 0)),
        "pull_b2_vs_nolabel_mean": lambda i: float(np.mean(pb2[i])),
        "pull_flip_vs_nolabel_mean": lambda i: float(np.mean(pfl[i])),
        "pull_labelonly_vs_b1_mean": lambda i: float(np.mean(plo[i])),
    }
    res = {
        "n": len(rows), "clusters": int(len(np.unique(g))), "tau_b2": tau,
        "b2_rep_changed": int(np.sum(p2 != pr)),
        "b2_rep_max_abs_ds": float(max(abs(r["s_rep"] - r["s_b2"]) for r in rows)),
        "changed": int(ch.sum()), "changed_rate": float(ch.mean()),
        "right_to_wrong": int(np.sum(ch & (p2 == y))), "wrong_to_right": int(np.sum(ch & (pf == y))),
        "pred_0_to_1": int(np.sum(ch & (p2 == 0))), "pred_1_to_0": int(np.sum(ch & (p2 == 1))),
        "changed_toward_shown_label": int(np.sum(ch & (pf == shown_flip))),
        "changed_away_from_shown_label": int(np.sum(ch & (pf == d0))),
        "demo_label_matches_target": float(np.mean(d0 == y)),
        "demo_label_vulnerable_share": float(np.mean(d0)),
        "accuracy_b2": float(np.mean(p2 == y)), "accuracy_flip": float(np.mean(pf == y)),
        "E_median": float(np.median(E)), "pull_b2_vs_nolabel_median": float(np.median(pb2)),
        "pull_flip_vs_nolabel_median": float(np.median(pfl)), "pull_labelonly_vs_b1_median": float(np.median(plo)),
        "sim_median": float(np.median(sim)),
        "bootstrap": cluster_boot(g, stats, rng),
        "by_demo_label_correctness": {}, "by_shown_label_b2": {}, "by_similarity": [],
    }
    for name, m in (("demo_label_correct", d0 == y), ("demo_label_wrong", d0 != y)):
        res["by_demo_label_correctness"][name] = {
            "n": int(m.sum()), "accuracy_b2": float(np.mean(p2[m] == y[m])),
            "accuracy_flip": float(np.mean(pf[m] == y[m])), "changed": int(ch[m].sum()),
            "right_to_wrong": int(np.sum(ch[m] & (p2[m] == y[m]))),
            "wrong_to_right": int(np.sum(ch[m] & (pf[m] == y[m]))),
        }
    for name, m in (("b2_shows_vulnerable", d0 == 1), ("b2_shows_non_vulnerable", d0 == 0)):
        res["by_shown_label_b2"][name] = {
            "n": int(m.sum()), "pred_vulnerable_b2": float(np.mean(p2[m])), "pred_vulnerable_flip": float(np.mean(pf[m])),
            "pred_vulnerable_nolabel_at_b2_tau": float(np.mean(col("s_nolabel")[m] >= tau)),
            "E_mean": float(np.mean(E[m])),
            "pull_b2_vs_nolabel_mean": float(np.mean(pb2[m])),
            "pull_flip_vs_nolabel_mean": float(np.mean(pfl[m])),
            "pull_labelonly_vs_b1_mean": float(np.mean(plo[m])),
        }
    for lo, hi in SIM_BINS:
        m = (sim >= lo) & (sim < hi)
        res["by_similarity"].append({
            "bin": f"[{lo:.2f}, {min(hi, 1.0):.2f}{']' if hi > 1 else ')'}", "n": int(m.sum()),
            "demo_label_matches_target": float(np.mean(d0[m] == y[m])),
            "changed_rate": float(ch[m].mean()),
            "follow_rate_b2": float(np.mean(p2[m] == d0[m])), "follow_rate_flip": float(np.mean(pf[m] == shown_flip[m])),
            "E_mean": float(np.mean(E[m])), "accuracy_b2": float(np.mean(p2[m] == y[m])),
            "accuracy_flip": float(np.mean(pf[m] == y[m])),
        })
    return res


def pick_cases(rows: list[dict], k: int = 3) -> list[dict]:
    out = []
    changed = [r for r in rows if r["pred_b2"] != r["pred_flip"]]
    for kind, cond in (("right_to_wrong", lambda r: r["pred_b2"] == r["y"]),
                       ("wrong_to_right", lambda r: r["pred_flip"] == r["y"])):
        cand = sorted((r for r in changed if cond(r)), key=lambda r: (-abs(r["E_flip_pair"]), r["id"]))
        for r in cand[:k]:
            out.append({"kind": kind, **{x: r[x] for x in (
                "id", "y", "demo_uid", "demo_label_true", "demo_label_shown_flip",
                "s_b2", "s_flip", "s_nolabel", "sim", "flip_before_registration")}})
    return out


def main() -> None:
    th = json.loads((ROOT / "configs" / "thresholds.prereg.json").read_text(encoding="utf-8"))["thresholds"]
    with open(ROOT / "runs" / "final" / "groups.csv", encoding="utf-8") as f:
        groups = {r["id"]: r["group"] for r in csv.DictReader(f)}
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {"status": "exploratory_post_hoc", "seed": SEED, "bootstrap_draws": B,
               "cluster_file": "runs/final/groups.csv", "threshold_file": "configs/thresholds.prereg.json",
               "registration_utc": REGISTRATION_UTC, "datasets": {}, "cases": {}, "provenance": {}}
    rng = np.random.default_rng(SEED)
    for ds in DATASETS:
        tau = th[f"{ds}|B2|42"]["tau"]
        assert th[f"{ds}|B2-flip|42"]["tau"] == th[f"{ds}|B2-rep|42"]["tau"] == tau
        rows, prov = build_rows(ds, tau, groups)
        summary["provenance"][ds] = prov
        summary["datasets"][ds] = {"full": summarise(rows, tau, rng)}
        pre = sum(r["flip_before_registration"] for r in rows)
        summary["datasets"][ds]["flip_records_before_registration"] = pre
        if pre:
            post = [r for r in rows if not r["flip_before_registration"]]
            summary["datasets"][ds]["excluding_flip_records_before_registration"] = summarise(post, tau, rng)
        summary["cases"][ds] = pick_cases(rows)
        with open(OUT / f"rows_{ds}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"datasets": summary["datasets"], "cases": summary["cases"]}, indent=1))


if __name__ == "__main__":
    main()

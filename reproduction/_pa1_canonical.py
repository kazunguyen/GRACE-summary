"""Recompute the PA1 paired-analysis ledger with the canonical-B2 Step 6 meta-model scores.

Usage: python _pa1_canonical.py <step6_canonical_dir> <out_dir>

Runs Runs-management/analysis_pa1_20261111/recompute.py unchanged except for one function:
load_meta_scores reads the validation/test joins from the canonical Step 6 rerun
(<step6_canonical_dir>/<dataset>/joined_<split>.csv) instead of lock 44f00d19, and checks the
refit against that rerun's complementarity_step6.json. The locked H3-B features and their
hashes still come from the lock manifest. All other PA1 inputs and code paths are unchanged.
"""
import hashlib
import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "Runs-management" / "analysis_pa1_20261111" / "recompute.py"


def main() -> None:
    canon = Path(sys.argv[1]).resolve()
    out = sys.argv[2]
    spec = importlib.util.spec_from_file_location("pa1_recompute", SCRIPT)
    pa1 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pa1)
    canon_rel = canon.relative_to(ROOT).as_posix()

    def load_meta_scores(ds, ids, labels, groups, audit):
        sys.path.insert(0, str(ROOT / pa1.STEP6 / "src"))
        import step6_complementarity as step6

        source = f"{pa1.STEP6}/src/step6_complementarity.py"
        audit[source] = hashlib.sha256((ROOT / source).read_bytes()).hexdigest()
        base = pa1.load_json(f"{pa1.META_RUN}/analysis_manifest.json", audit)
        previous = pa1.load_json(f"{canon_rel}/{ds}/complementarity_step6.json", audit)["p_pre_vs_p_post"]
        inputs = []
        for split in ("validation", "test"):
            rows = pa1.load_csv(f"{canon_rel}/{ds}/joined_{split}.csv", audit)
            h3b = base["inputs"][f"{ds}/{split}"]["h3b"]
            path = f"{pa1.STEP6}/{base['h3b_export_root']}/{h3b['xpre_path']}"
            audit[path] = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            if not pa1.hash_matches(path, h3b["xpre_sha256"]):
                raise ValueError(f"Locked H3-B feature hash mismatch: {ds}/{split}")
            with np.load(ROOT / path, allow_pickle=False) as archive:
                pos = {str(i): n for n, i in enumerate(archive["ids"])}
                X = np.asarray(archive["X"][[pos[r["id"]] for r in rows]], dtype=np.float64)
            inputs.extend([X, np.array([int(r["y"]) for r in rows]),
                           np.array([float(r["s_llm"]) for r in rows]),
                           np.array([bool(int(r["valid"])) for r in rows]),
                           np.array([float(r["p_gate"]) for r in rows]),
                           np.array([r["group"] for r in rows])])
        keyed = pa1.by_id(rows, f"{canon_rel}/{ds}/joined_test.csv")
        if set(keyed) != set(ids) or any(
            (int(keyed[i]["y"]), keyed[i]["group"]) != (label, str(group))
            for i, label, group in zip(ids, labels, groups)
        ):
            raise ValueError(f"Step 6 test IDs, labels or clusters differ from paired-analysis inputs: {ds}")
        fitted = {}
        result = step6._fit_paired_meta(pa1.stats, *inputs, test_scores=fitted)
        taus = result["thresholds_selected_on_validation_oof"]
        for name in ("P_pre", "P_post"):
            if taus[name] != previous["thresholds_selected_on_validation_oof"][name]:
                raise ValueError(f"Canonical Step 6 OOF threshold was not reproduced: {ds}/{name}")
            checks = [(m, result["test"][name]["metrics"][m], previous["test"][name]["metrics"][m])
                      for m in ("mcc", "balanced_accuracy", "f1")]
            checks.append(("auroc", result["test"][name]["auroc"], previous["test"][name]["auroc"]))
            for metric, new, old in checks:
                if not np.isclose(new, old, atol=pa1.STEP6_ATOL, rtol=0):
                    raise ValueError(f"Canonical Step 6 test {metric} was not reproduced: {ds}/{name}")
        pos = {r["id"]: n for n, r in enumerate(rows)}
        order = [pos[i] for i in ids]
        print(f"{ds}: canonical Step 6 thresholds and test metrics reproduced", flush=True)
        return {k: v[order] for k, v in fitted.items()}, {"P-PRE": taus["P_pre"], "P-POST": taus["P_post"]}

    pa1.load_meta_scores = load_meta_scores
    sys.argv = [str(SCRIPT), "--out", out]
    pa1.main()


if __name__ == "__main__":
    main()

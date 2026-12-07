"""Redraw the four paper figures (ROC and operating points, Devign and ReVeal) with the donor-bank SUP-LR anchor.

Script version of [Official]-Paper/figures/generating-figures/generate_figures_wsl.ipynb (Dũng). Same kit
(grace_diag_kit v1.2, SHA-256 2b29dfd3…), same test records and manifests, each checked against the PA1 provenance,
same label fixes and the same call figures(data, {}, out, arms=("B0", "B2", "SUP-LR"), seed=42). Two changes:
  - paths are relative to this repository instead of a fixed path on Dũng's machine;
  - SUP-LR is read from --anchor (default: reproduction/donor_sup_tol1e8_20261207/anchor, the donor-bank fit with
    tol 1e-8 used in the paper), checked against that folder's SHA256SUMS.txt. The notebook read the first
    full-train anchor (STEP6_supervised_anchors/runs/anchor/locked_step6_20261108), which no longer matches Table A.

Run from the repository root (Linux or WSL; numpy, scipy, scikit-learn 1.5.2, matplotlib, pillow):
    python reproduction/figures/make_paper_figures.py [--out "[Official]-Paper/figures"]
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "docs/20261111/grace_diag_kit.zip"
KIT_SHA256 = "2b29dfd3a369c7defecc506af2db9aa18d0c3ce8fdb6970b47734bf471fb2a2b"
PROVENANCE = ROOT / "Runs-management/analysis_pa1_20261111/full_tables/provenance.json"
PROVENANCE_SHA256 = "500d56d07124716919fb90949fc3bdb7cdef1146701c715fb9304f29d54ef647"
MANIFESTS = ROOT / "01_Author_Baseline_Unified/output/research_freeze_20261101"
SIZES = {"devign": 2732, "reveal": 2274}
ARMS = {"B0", "B1", "B1-shuf", "B2", "B2-flip", "B2-rep", "B2-rand", "B2-nolabel", "B2-labelonly"}
EXCLUDED = ("/b1h2_test_latest/", "/b3_verified_patch_test_10h/")


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def digest_lf(path: Path) -> str:
    """SHA-256 of the file with CRLF normalised to LF (Windows checkouts may convert line endings)."""
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check(path: Path, expected: str) -> None:
    if expected not in (digest(path), digest_lf(path)):
        raise SystemExit(f"SHA-256 mismatch: {path}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--anchor", type=Path, default=ROOT / "reproduction/donor_sup_tol1e8_20261207/anchor")
    ap.add_argument("--out", type=Path, default=ROOT / "[Official]-Paper/figures")
    a = ap.parse_args()
    check(KIT, KIT_SHA256)
    check(PROVENANCE, PROVENANCE_SHA256)
    inputs = json.loads(PROVENANCE.read_text(encoding="utf-8"))["inputs_sha256"]
    sums = {}
    for line in (a.anchor / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            sums[name.strip().lstrip("*")] = h

    sources = [ROOT / n for n in inputs if n.endswith("/test/records.jsonl") and not any(x in n for x in EXCLUDED)]
    if len(sources) != len(SIZES) * len(ARMS):
        raise SystemExit(f"unexpected number of test record files: {len(sources)}")
    for s in sources:
        check(s, inputs[s.relative_to(ROOT).as_posix()])
    labels, anchors = {}, {}
    for ds, n in SIZES.items():
        m = MANIFESTS / ds / "test_manifest.jsonl"
        check(m, inputs[m.relative_to(ROOT).as_posix()])
        rows = [json.loads(x) for x in m.read_text(encoding="utf-8").splitlines() if x.strip()]
        labels[ds] = {str(r["id"]): r["label"] for r in rows}
        if len(labels[ds]) != n:
            raise SystemExit(f"{ds}: manifest has {len(labels[ds])} IDs")
        anchors[ds] = a.anchor / ds / "anchor_scores.csv"
        check(anchors[ds], sums[f"{ds}/anchor_scores.csv"])

    with TemporaryDirectory(prefix="grace-figures-") as tmp:
        scratch = Path(tmp)
        with ZipFile(KIT) as z:
            z.extractall(scratch)
        kit = scratch / "grace_diag_kit"
        runs = scratch / "records"
        subprocess.run([sys.executable, "-X", "utf8", str(kit / "scripts/import_records.py"),
                        "--src", *map(str, sources), "--dst", str(runs)], check=True, stdout=subprocess.DEVNULL)
        sys.path.insert(0, str(kit / "src"))
        from grace_diag.evaluate_final import figures, load_anchor, load_runs  # noqa: E402
        from matplotlib.figure import Figure  # noqa: E402

        data = load_runs(runs)
        if set(data) != {(ds, arm, 42, "test") for ds in SIZES for arm in ARMS}:
            raise SystemExit("record groups differ from the expected arms")
        for (ds, arm, _, _), recs in data.items():
            if recs.keys() != labels[ds].keys() or any(r["label"] != labels[ds][i] for i, r in recs.items()):
                raise SystemExit(f"IDs or labels differ from the manifest: {ds}/{arm}")
        for ds, f in anchors.items():
            with f.open(encoding="utf-8", newline="") as src:
                ids = [r["id"] for r in csv.DictReader(src)
                       if (r["dataset"], r["arm"], r["split"], r["seed"]) == (ds, "SUP-LR", "test", "42")]
            if len(ids) != SIZES[ds] or set(ids) != set(labels[ds]):
                raise SystemExit(f"SUP-LR test IDs differ from the manifest: {ds}")
            load_anchor(f, {(ds, "test"): labels[ds]}, data)
            anc = data[(ds, "SUP-LR", 42, "test")]
            if anc.keys() != labels[ds].keys() or not all(np.isfinite(r["s"]) and 0 <= r["s"] <= 1 for r in anc.values()):
                raise SystemExit(f"SUP-LR scores incomplete or out of range: {ds}")

        staged = scratch / "plots"
        staged.mkdir()
        save = Figure.savefig

        def save_readable(fig, filename, *args, **kwargs):     # label fixes of the notebook, unchanged
            ax = fig.axes[0]
            ax.set_title(ax.get_title().replace("devign", "Devign").replace("reveal", "ReVeal"))
            if Path(filename).name.startswith("fig_operating_points_"):
                ax.set_xlabel("Positive prediction rate (s ≥ 0.5)")
                by_point = {}
                for t in ax.texts:
                    by_point.setdefault(t.xy, []).append(t)
                for group in by_point.values():
                    if len(group) < 2:
                        continue
                    first, *rest = group
                    first.set_text(" / ".join(t.get_text() for t in group))
                    first.set_position((-4, 4))
                    first.set_horizontalalignment("right")
                    for t in rest:
                        t.remove()
                fig.tight_layout()
            return save(fig, filename, *args, **kwargs)

        with patch.object(Figure, "savefig", save_readable):
            figures(data, {}, staged, arms=("B0", "B2", "SUP-LR"), seed=42)
        pngs = sorted(staged.glob("*.png"))
        want = {f"fig_{k}_{ds}.png" for k in ("roc", "operating_points") for ds in SIZES}
        if {p.name for p in pngs} != want:
            raise SystemExit(f"unexpected figures: {[p.name for p in pngs]}")
        a.out.mkdir(parents=True, exist_ok=True)
        for p in pngs:
            shutil.copyfile(p, a.out / p.name)
            print(p.name, digest(a.out / p.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

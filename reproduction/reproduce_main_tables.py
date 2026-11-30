"""Rebuild the main GRACE tables from the scores stored in this repository and check them.

Stages (each runs in its own process and logs to <work>/logs):
  1. inputs   kit v1.2 zip hash; 30 test record sources and 30 committed validation records
              against runs/final/source_inventory.json
  2. import   normalise the 30 test sources with the kit's import_records.py, add the committed
              validation records, and check all 60 records.jsonl hashes against the inventory
  3. tables   Tables A/B/C with the kit's evaluate_final, registered and corrected thresholds,
              compared byte for byte with [Official]-Paper/evidence/tables_*/
  4. step6    Step 6 with canonical B2 (Table D, repair/harm, routing), compared with the tracked
              rerun of 25/11 in STEP6_supervised_anchors/runs/complementarity_step6/
  5. pa1      paired-analysis ledger (contrasts with Holm over 22 comparisons, sensitivity at the
              locked B2 threshold) with the canonical Step 6 scores; first rebuilds the committed
              ledger of 11/11 as a control and compares it byte for byte (--no-pa1-control skips it)

No inference is run. Outputs go to --work (default runs/reproduce, ignored by git).
Usage: python reproduction/reproduce_main_tables.py [--work DIR] [--no-pa1-control] [--skip STAGE ...]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "reproduction"
KIT_ZIP = ROOT / "docs" / "20261111" / "grace_diag_kit.zip"
INVENTORY = ROOT / "runs" / "final" / "source_inventory.json"
GROUPS_CSV = ROOT / "runs" / "final" / "groups.csv"
EVIDENCE = ROOT / "[Official]-Paper" / "evidence"
PROTOCOL = ROOT / "configs" / "protocol.yaml"
THRESHOLDS = {"tables_prereg": ROOT / "configs" / "thresholds.prereg.json",
              "tables_corrected": ROOT / "configs" / "thresholds_corrected.json"}
ANCHORS = [ROOT / "STEP6_supervised_anchors" / "runs" / "anchor" / "locked_step6_20261108" / ds / "anchor_scores.csv"
           for ds in ("devign", "reveal")]
STEP6_NAME = "step6_lock_64fb2c99d904_rerun_canonical_b2_20261125"
STEP6_TRACKED = ROOT / "STEP6_supervised_anchors" / "runs" / "complementarity_step6" / STEP6_NAME
PA1_LEDGER = ROOT / "Runs-management" / "analysis_pa1_20261111" / "full_tables"
PINNED = {"numpy": "2.1.3", "scipy": "1.15.3", "scikit-learn": "1.5.2", "PyYAML": "6.0.2", "matplotlib": "3.10.1"}
STAGES = ("inputs", "import", "tables", "step6", "pa1")
KEY = ("dataset", "partition", "arm_a", "arm_b", "seed", "comparison_role", "metric", "threshold_policy")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_lf(path: Path) -> str:
    """SHA-256 of the file with CRLF normalised to LF (Windows checkouts may convert line endings)."""
    return sha_bytes(path.read_bytes().replace(b"\r\n", b"\n"))


def matches(path: Path, expected: str) -> bool:
    """True when the file equals the recorded hash as is, with LF endings, or with CRLF endings.

    The 13/11 import ran on Windows, so the inventory hashes some records.jsonl files with CRLF
    endings; a Linux run of import_records.py writes LF. Content is identical either way."""
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    return expected in (sha_bytes(raw), sha_bytes(lf), sha_bytes(lf.replace(b"\n", b"\r\n")))


class Run:
    def __init__(self, work: Path):
        self.work = work
        self.logs = work / "logs"
        self.logs.mkdir(parents=True, exist_ok=True)
        self.checks: list[dict] = []
        self.steps: list[dict] = []

    def check(self, stage: str, name: str, ok: bool, detail: str = "") -> bool:
        self.checks.append({"stage": stage, "check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}{': ' + detail if detail else ''}", flush=True)
        return ok

    def note(self, stage: str, name: str, detail: str) -> None:
        self.checks.append({"stage": stage, "check": name, "status": "INFO", "detail": detail})
        print(f"  [INFO] {name}: {detail}", flush=True)

    def call(self, name: str, argv: list, env_extra: dict | None = None) -> int:
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        env.update(env_extra or {})
        t0 = time.time()
        p = subprocess.run([str(a) for a in argv], cwd=ROOT, env=env, capture_output=True)
        (self.logs / f"{name}.stdout.txt").write_bytes(p.stdout)
        (self.logs / f"{name}.stderr.txt").write_bytes(p.stderr)
        self.steps.append({"step": name, "exit": p.returncode, "seconds": round(time.time() - t0, 1),
                           "argv": [str(a).replace(str(ROOT), "<repo>") for a in argv]})
        print(f"  {name}: exit {p.returncode} ({time.time() - t0:.0f}s)", flush=True)
        return p.returncode


def stage_inputs(r: Run, inv: dict) -> None:
    print("[1] inputs", flush=True)
    r.check("inputs", "kit v1.2 zip SHA-256 = inventory kit_sha256", matches(KIT_ZIP, inv["kit_sha256"]), inv["kit_sha256"][:12])
    kit_dir = r.work / "kit"
    shutil.rmtree(kit_dir, ignore_errors=True)
    with zipfile.ZipFile(KIT_ZIP) as z:
        z.extractall(kit_dir)
    test = [g for g in inv["groups"] if "/test/" in g["key"]]
    val = [g for g in inv["groups"] if "/validation/" in g["key"]]
    bad = [g["key"] for g in test if not (ROOT / g["source"].replace("\\", "/")).exists()
           or not matches(ROOT / g["source"].replace("\\", "/"), g["source_sha256"])]
    r.check("inputs", f"{len(test)} test sources present with inventory SHA-256", not bad, ", ".join(bad))
    bad = [g["key"] for g in val if not matches(ROOT / "runs" / "final" / g["key"] / "records.jsonl", g["records_sha256"])]
    r.check("inputs", f"{len(val)} committed validation records match inventory SHA-256", not bad, ", ".join(bad))


def stage_import(r: Run, inv: dict) -> None:
    print("[2] import", flush=True)
    final = r.work / "final"
    shutil.rmtree(final, ignore_errors=True)
    test = [g for g in inv["groups"] if "/test/" in g["key"]]
    srcs = [ROOT / g["source"].replace("\\", "/") for g in test]
    rc = r.call("import_records_test", [sys.executable, r.work / "kit" / "grace_diag_kit" / "scripts" / "import_records.py",
                                        "--src", *srcs, "--dst", final, "--groups-csv", GROUPS_CSV])
    r.check("import", "import_records.py exit 0", rc == 0)
    for g in inv["groups"]:
        if "/validation/" in g["key"]:
            dst = final / g["key"] / "records.jsonl"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "runs" / "final" / g["key"] / "records.jsonl", dst)
    bad = []
    for g in inv["groups"]:
        p = final / g["key"] / "records.jsonl"
        if not p.exists() or not matches(p, g["records_sha256"]):
            bad.append(g["key"])
    r.check("import", f"{len(inv['groups'])}/{len(inv['groups'])} records.jsonl match inventory records_sha256"
            if not bad else "records.jsonl match inventory records_sha256", not bad, ", ".join(bad))
    anchor = r.work / "anchor_scores.csv"
    lines = []
    for i, p in enumerate(ANCHORS):
        rows = p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8").splitlines()
        lines.extend(rows if i == 0 else rows[1:])
    anchor.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    r.note("import", "SUP anchor scores", f"{len(lines) - 1} rows from {len(ANCHORS)} anchor_scores.csv")


def stage_tables(r: Run) -> None:
    print("[3] tables (5,000 cluster-bootstrap draws each; slow)", flush=True)
    kit_src = r.work / "kit" / "grace_diag_kit" / "src"
    for name, thr in THRESHOLDS.items():
        out = r.work / name
        shutil.rmtree(out, ignore_errors=True)
        rc = r.call(f"evaluate_final_{name}",
                    [sys.executable, "-m", "grace_diag.evaluate_final", "--runs", r.work / "final",
                     "--protocol", PROTOCOL, "--anchor-csv", r.work / "anchor_scores.csv",
                     "--thresholds", thr, "--out", out],
                    {"PYTHONPATH": str(kit_src)})
        r.check("tables", f"{name}: evaluate_final exit 0", rc == 0)
        for f in ("table_A_metrics.csv", "table_B_contrasts.csv", "table_C_sensitivity.csv"):
            got, want = out / f, EVIDENCE / name / f
            ok = got.exists() and sha_lf(got) == sha_lf(want)
            r.check("tables", f"{name}/{f} byte-identical to paper evidence", ok,
                    sha_lf(want)[:12] if ok else f"got {sha_lf(got)[:12] if got.exists() else 'missing'}, want {sha_lf(want)[:12]}")


def stage_step6(r: Run) -> dict:
    print("[4] step6 (canonical B2)", flush=True)
    out_root = r.work / "step6"
    shutil.rmtree(out_root, ignore_errors=True)
    rc = r.call("step6_canonical", [sys.executable, HERE / "_step6_canonical.py", out_root])
    r.check("step6", "Step 6 canonical rerun exit 0", rc == 0)
    got_dir = out_root / STEP6_NAME
    for ds in ("devign", "reveal"):
        for f in ("complementarity_step6.json", "joined_validation.csv", "joined_test.csv"):
            got, want = got_dir / ds / f, STEP6_TRACKED / ds / f
            ok = got.exists() and sha_lf(got) == sha_lf(want)
            r.check("step6", f"{ds}/{f} identical to tracked 25/11 rerun", ok, sha_lf(want)[:12])
    summary = json.loads((got_dir / "rerun_summary.json").read_text(encoding="utf-8")) if (got_dir / "rerun_summary.json").exists() else {}
    table_d = {}
    for ds, d in summary.get("datasets", {}).items():
        sh, rep = d["table_d_shared_threshold"], d["h5_3_repair_percentiles"]["H3B_GATE"]
        ci = sh["delta_mcc_ci95"]
        table_d[ds] = {"tau_shared": sh["tau_shared"], "mcc_pre": sh["mcc_pre"], "mcc_post": sh["mcc_post"],
                       "delta_mcc": ci["delta"], "ci_lo": ci["lo"], "ci_hi": ci["hi"],
                       "repairs": rep["llm_correct_repairs"], "random_p95": rep["p95"],
                       "h5_3_met_at_p95": rep["criterion_registered_p95_met"]}
        r.note("step6", f"{ds} Table D", f"dMCC {ci['delta']:+.4f} [{ci['lo']:+.4f}; {ci['hi']:+.4f}] at tau {sh['tau_shared']}; "
               f"repairs {rep['llm_correct_repairs']} vs random p95 {rep['p95']}")
    return table_d


def _read_ledger(path: Path) -> dict:
    with path.open(encoding="utf-8", newline="") as f:
        return {tuple(row[k] for k in KEY): row for row in csv.DictReader(f)}


def stage_pa1(r: Run, control: bool) -> None:
    print("[5] pa1 ledger", flush=True)
    if control:
        out = r.work / "pa1_control"
        shutil.rmtree(out, ignore_errors=True)
        rc = r.call("pa1_control", [sys.executable, ROOT / "Runs-management" / "analysis_pa1_20261111" / "recompute.py", "--out", out])
        r.check("pa1", "control (lock 44f00d19) exit 0", rc == 0)
        for f in ("contrasts.csv", "sensitivity.csv"):
            ok = (out / f).exists() and sha_lf(out / f) == sha_lf(PA1_LEDGER / f)
            r.check("pa1", f"control {f} byte-identical to committed ledger", ok, sha_lf(PA1_LEDGER / f)[:12])
    out = r.work / "pa1_canonical"
    shutil.rmtree(out, ignore_errors=True)
    rc = r.call("pa1_canonical", [sys.executable, HERE / "_pa1_canonical.py", r.work / "step6" / STEP6_NAME, out])
    if not r.check("pa1", "canonical Step 6 ledger exit 0", rc == 0):
        return
    r.check("pa1", "sensitivity.csv unchanged by canonical Step 6",
            sha_lf(out / "sensitivity.csv") == sha_lf(PA1_LEDGER / "sensitivity.csv"))
    old, new = _read_ledger(PA1_LEDGER / "contrasts.csv"), _read_ledger(out / "contrasts.csv")
    r.check("pa1", "same contrast rows as committed ledger", set(old) == set(new), f"{len(new)} rows")
    diff_rows, other = [], []
    for k in sorted(set(old) & set(new)):
        for col in old[k]:
            if old[k][col] != new[k][col]:
                meta = "P-PRE" in (k[2], k[3])
                (diff_rows if meta or "holm" in col else other).append({**dict(zip(KEY, k)), "column": col,
                                                                        "committed": old[k][col], "canonical": new[k][col]})
    r.check("pa1", "only P-PRE/P-POST rows and Holm-adjusted p-values change", not other,
            f"{len(other)} unexpected changes" if other else f"{len(diff_rows)} expected cell changes")
    with (r.work / "pa1_canonical_vs_committed.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, [*KEY, "column", "committed", "canonical"])
        w.writeheader()
        w.writerows(diff_rows + other)
    verdicts = [d for d in diff_rows if d["column"] == "interval_verdict"]
    r.note("pa1", "interval verdicts changed", str(len(verdicts)) if verdicts else "none")


def write_report(r: Run, args, table_d: dict) -> None:
    versions = {n: importlib.metadata.version(n) for n in PINNED}
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "reproduction", "configs", "runs/final",
                            "STEP6_supervised_anchors/src", "Runs-management/analysis_pa1_20261111"],
                           cwd=ROOT, capture_output=True, text=True).stdout.strip()
    n_fail = sum(c["status"] == "FAIL" for c in r.checks)
    report = {"schema": "grace_reproduce_main_tables_v1", "git_head": head, "relevant_paths_dirty": bool(dirty),
              "python": platform.python_version(), "platform": platform.platform(), "versions": versions,
              "pinned": PINNED, "stages": [s for s in STAGES if s not in args.skip],
              "with_pa1_control": args.with_pa1_control, "checks": r.checks, "steps": r.steps,
              "table_d_canonical": table_d, "result": "PASS" if n_fail == 0 else f"FAIL ({n_fail})"}
    (r.work / "reproduction_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Reproduction report", "",
             f"- Result: **{report['result']}**",
             f"- Commit: `{head}`" + (" (relevant paths have local changes)" if dirty else ""),
             f"- Python {report['python']} on {report['platform']}",
             "- Versions: " + ", ".join(f"{k} {v}" + ("" if v == PINNED[k] else f" (pinned {PINNED[k]})") for k, v in versions.items()),
             "", "| Stage | Check | Status | Detail |", "|---|---|---|---|"]
    lines += [f"| {c['stage']} | {c['check']} | {c['status']} | {c['detail']} |" for c in r.checks]
    lines += ["", "| Step | Exit | Seconds |", "|---|---:|---:|"]
    lines += [f"| {s['step']} | {s['exit']} | {s['seconds']} |" for s in r.steps]
    (r.work / "REPRODUCTION_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{report['result']}: {r.work / 'REPRODUCTION_REPORT.md'}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", type=Path, default=ROOT / "runs" / "reproduce")
    ap.add_argument("--no-pa1-control", dest="with_pa1_control", action="store_false",
                    help="skip rebuilding the committed 11/11 ledger (about 4 minutes)")
    ap.add_argument("--skip", nargs="*", default=[], choices=STAGES)
    args = ap.parse_args()
    work = args.work.resolve()
    try:
        work.relative_to(ROOT)
    except ValueError:
        ap.error("--work must be inside the repository (the Step 6 script reports paths relative to it)")
    r = Run(work)
    versions = {n: importlib.metadata.version(n) for n in PINNED}
    off = {n: v for n, v in versions.items() if v != PINNED[n]}
    if off:
        print(f"WARNING: versions differ from reproduction/requirements.txt: {off}", flush=True)
    inv = json.loads(INVENTORY.read_text(encoding="utf-8"))
    table_d = {}
    if "inputs" not in args.skip:
        stage_inputs(r, inv)
    if "import" not in args.skip:
        stage_import(r, inv)
    if "tables" not in args.skip:
        stage_tables(r)
    if "step6" not in args.skip:
        table_d = stage_step6(r)
    if "pa1" not in args.skip:
        stage_pa1(r, args.with_pa1_control)
    write_report(r, args, table_d)
    return 0 if all(c["status"] != "FAIL" for c in r.checks) else 1


if __name__ == "__main__":
    sys.exit(main())

"""Finalize a rendered B3 test prompt release after exact-tokenizer audit."""
import hashlib, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Runs-management/b3_verified_patch_v1/test_release_20261109_v1"
EXPECTED = {"devign": 2732, "reveal": 2274}
ARCHIVE = ROOT / "Runs-management/grace_15arms_prompts_and_clean_specs.zip"
THRESHOLDS = ROOT / "Runs-management/b3_verified_patch_v1/threshold_release_20261109_v1"
RUNTIME_LOCK = ROOT / "Runs-management/b3_lznt_linuxfix_20261109/b3_dual/code/inference_runtime_lock.json"
POOLS = {"devign": ROOT / "Runs-management/b3_verified_patch_v1/release_20261108_v5/pools/eligible_pairs.devign.jsonl",
         "reveal": ROOT / "Runs-management/b3_verified_patch_v1/reveal_reviewed_pool_20261108/eligible_pairs.reveal.jsonl"}
def digest(b): return hashlib.sha256(b).hexdigest()
def main():
    datasets = {}
    for ds, n in EXPECTED.items():
        prompt = (OUT / f"kaggle_input/prompts/{ds}.jsonl").read_bytes()
        census = (OUT / f"audit/{ds}_prompt_census.jsonl").read_bytes()
        rows = [json.loads(x) for x in prompt.decode().splitlines() if x]
        cr = [json.loads(x) for x in census.decode().splitlines() if x]
        pool = POOLS[ds].read_bytes()
        lock_path = THRESHOLDS / f"{ds}_threshold_lock.json"
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        if len(rows) != n or len(cr) != n or len({r["id"] for r in rows}) != n:
            raise ValueError(f"Census mismatch {ds}")
        if any(any(k in r for k in ("label", "target", "target_label")) for r in rows):
            raise ValueError(f"Label in prompt records {ds}")
        if lock["application_identity"]["pool_sha256"] != digest(pool):
            raise ValueError(f"Pool differs from threshold lock {ds}")
        for row in rows:
            if digest(row["prompt"].encode()) != row["prompt_sha256"]: raise ValueError("Prompt hash mismatch")
        datasets[ds] = {"expected":n,"rows":len(rows),"prompts_sha256":digest(prompt),
          "census_sha256":digest(census),"pool_sha256":digest(pool),"threshold_lock_sha256":digest(lock_path.read_bytes()),
          "tau_star":lock["tau_star"],"threshold_scope":lock["fit_split"],"unique_ids":True,
          "no_label_fields":True,"all_prompt_hashes_valid":True}
        lock_out = OUT / f"kaggle_input/threshold_locks/{ds}_threshold_lock.json"
        lock_out.parent.mkdir(parents=True, exist_ok=True)
        lock_out.write_bytes(lock_path.read_bytes())
    runtime_out = OUT / "kaggle_input/inference_runtime_lock.json"
    runtime_out.write_bytes(RUNTIME_LOCK.read_bytes())
    labels = json.loads((OUT/"private_evaluation_only/test_labels.json").read_text(encoding="utf-8"))
    if len(labels) != sum(EXPECTED.values()): raise ValueError("Private label census mismatch")
    members = {}
    for p in sorted((OUT/"kaggle_input").rglob("*")):
        if p.is_file() and p.name != "test_prompt_manifest.json":
            members[p.relative_to(OUT/"kaggle_input").as_posix()] = p.read_bytes()
    if any("label" in name.lower() for name in members): raise ValueError("Label-named member in Kaggle package")
    archive_path = OUT/"kaggle_input.zip"
    with zipfile.ZipFile(archive_path,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name, raw in members.items(): z.writestr(name,raw)
    root = {"schema":"grace_b3_test_release_v1","release_id":"b3_test_release_20261109_v1",
      "status":"SEALED_TEST_DELIVERY","method_id":"b3-verified-patch-v1","arm":"B3","seed":42,
      "fit_split":"validation","inference_split":"test","model_sha256":"f6050b4da22869aa3fb9d94bb3314e9fc5a027d4741c1f97761c387d6b2b2335",
      "tokenizer_revision":"b2cff646eb4bb1d68355c01b18ae02e7cf42d120",
      "runtime_contract_sha256":"4c9c3bcff5e9fd32532d7edf85df7a961e45ec9c64bee3df8833d986a2eb276e",
      "threshold_application_worker_sha256":"50616cbd3fc140632578421d45c3c45a9025c03c4cffc218d79f0210375ae3ed",
      "test_worker_sha256":digest((OUT/"worker/kaggle_inference_test.py").read_bytes()),
      "runtime_lock_member":"inference_runtime_lock.json",
      "runtime_lock_sha256":digest(RUNTIME_LOCK.read_bytes()),
      "datasets":datasets,"threshold_lock_sha256":{d:datasets[d]["threshold_lock_sha256"] for d in datasets},
      "labels_in_kaggle_input":False,"private_label_sha256":digest((OUT/"private_evaluation_only/test_labels.json").read_bytes()),
      "frozen_specs_zip_sha256":digest(ARCHIVE.read_bytes()),"kaggle_input_members_sha256":{k:digest(v) for k,v in members.items()},
      "kaggle_input_archive_sha256":digest(archive_path.read_bytes()),
      "notes":"Test labels remain local; threshold locks were fitted on validation only. No threshold re-fit on test."}
    raw=(json.dumps(root,indent=2,ensure_ascii=False)+"\n").encode()
    manifest=OUT/"test_release_manifest.json"; manifest.write_bytes(raw)
    (OUT/"test_release_manifest.sha256").write_text(digest(raw)+"  test_release_manifest.json\n",encoding="ascii")
    (OUT/"audit/prompt_audit_report.json").write_text(json.dumps({"status":"PASS","total":sum(EXPECTED.values()),"labels_in_kaggle_input":False,"datasets":datasets},indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"SEALED_TEST_DELIVERY","total":sum(EXPECTED.values()),"archive_sha256":root["kaggle_input_archive_sha256"],"datasets":datasets},indent=2))
if __name__=="__main__": main()

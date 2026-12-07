"""Generate a label-free test worker by applying audited transformations."""
from pathlib import Path
import ast, hashlib, json

R=Path(__file__).resolve().parents[1]
src=R/'Runs-management/b3_lznt_linuxfix_20261109/b3_dual/code/kaggle_inference.py'
out=R/'Runs-management/b3_verified_patch_v1/test_release_20261109_v1/worker/kaggle_inference_test.py'
s=src.read_text(encoding='utf-8')
old="from b3_delivery_runtime import load_input_root, validate_bundle, run_identity, checked_records\nINPUT_ROOT = load_input_root('/kaggle/working/inference_input_manifest.json', os.environ['B3_INPUT_ROOT_SHA256'])"
new="""from b3_test_runtime import load_manifest, read_input_directory, validate_members, read_dataset_rows, load_threshold, run_identity as test_run_identity, checked_records as checked_test_records
INPUT_ROOT = load_manifest(os.environ['B3_TEST_MANIFEST_PATH'], os.environ['B3_TEST_MANIFEST_SHA256'])
TEST_MEMBERS = validate_members(read_input_directory(os.environ['B3_TEST_INPUT_DIR']), INPUT_ROOT)
TEST_ROWS = {ds: read_dataset_rows(TEST_MEMBERS, INPUT_ROOT, ds) for ds in ('devign', 'reveal')}
TEST_THRESHOLDS = {ds: load_threshold(INPUT_ROOT, TEST_MEMBERS, ds) for ds in ('devign', 'reveal')}
TOKENIZER_PATH = RUNTIME['tokenizer']['repo']"""
assert s.count(old)==1
s=s.replace(old,new)
a=s.index('def load_bundle(bundle):'); b=s.index('\ndef run_batch(',a)
fn="""def load_bundle(bundle):
    dataset = str(bundle).lower()
    if dataset not in TEST_ROWS: raise ValueError(f'Unknown test dataset: {dataset}')
    return ({'arm':'B3','seed':42,'dataset':dataset,'split':'test',
        'prompts_sha256':INPUT_ROOT['datasets'][dataset]['prompts_sha256'],
        'tokenizer':TOKENIZER_PATH,'tokenizer_revision':INPUT_ROOT['tokenizer_revision'],
        'prompt_budget_tokens':8192,'model_repo':'Qwen/Qwen3-Coder-30B-A3B-Instruct',
        'quantization':'Q4_K_M'}, TEST_ROWS[dataset])

"""
s=s[:a]+fn+s[b:]
s=s.replace("INPUT_ROOT['bundle_sha256']", "INPUT_ROOT['kaggle_input_archive_sha256']")
s=s.replace('run_identity(INPUT_ROOT)', 'test_run_identity(INPUT_ROOT, dataset)')
s=s.replace('checked_records(status_path.parent, INPUT_ROOT, rows)', 'checked_test_records(status_path.parent, INPUT_ROOT, rows, dataset)')
s=s.replace("            'b3_input_identity': test_run_identity(INPUT_ROOT, dataset),\n", '')
s=s.replace("'bundle_transport': 'verified_member_directory_v1',", "'bundle_transport': 'verified_test_archive_v1',\n            'b3_test_identity': test_run_identity(INPUT_ROOT, dataset),\n            'threshold_lock_sha256': INPUT_ROOT['threshold_lock_sha256'][dataset],\n            'threshold_tau': TEST_THRESHOLDS[dataset],")
s=s.replace("row = {k: item[k] for k in ('id', 'dataset', 'split', 'label', 'prompt_sha256') if k in item}", "row = {k: item[k] for k in ('id', 'dataset', 'split', 'prompt_sha256')}")
s=s.replace("row.update(scores, arm=arm, raw=raw, response_valid=raw in ('0', '1'), valid=True,", "row.update(scores, arm=arm, raw=raw, response_valid=raw in ('0', '1'), valid=True,\n                           threshold_tau=TEST_THRESHOLDS[dataset], threshold_prediction=int(scores['s'] >= TEST_THRESHOLDS[dataset]),")
old_eval="""        metrics = evaluate_output(output)
        (out / 'evaluation.json').write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding='utf-8')
        progress.update(state='complete', completed=len(rows), evaluation=str(out / 'evaluation.json'))"""
new_eval="""        verified = checked_test_records(status_path.parent, INPUT_ROOT, rows, dataset)
        if verified != len(rows): raise ValueError(f'Test census incomplete: {verified}/{len(rows)}')
        progress.update(state='complete', completed=len(rows), score_records=str(output))"""
assert s.count(old_eval)==1
s=s.replace(old_eval,new_eval)
for bad in ('def evaluate_output','[\'label\']',"'label':",'b3_delivery_runtime','load_input_root','validate_bundle'):
    assert bad not in s, f'Forbidden validation path left: {bad}'
out.parent.mkdir(parents=True,exist_ok=True); out.write_text(s,encoding='utf-8',newline='\n')
helper=(src.parent/'grace_runtime_contract.py').read_text(encoding='utf-8')
helper=helper.replace('from b3_delivery_runtime import native_log_check', 'from b3_native_runtime import native_log_check')
(out.parent/'grace_runtime_contract.py').write_text(helper,encoding='utf-8',newline='\n')
native=(src.parent/'b3_delivery_runtime.py').read_text(encoding='utf-8')
node=next(n for n in ast.parse(native).body if isinstance(n,ast.FunctionDef) and n.name=='native_log_check')
(out.parent/'b3_native_runtime.py').write_text('import re\n\n'+ast.get_source_segment(native,node)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'worker':str(out.relative_to(R)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size},indent=2))

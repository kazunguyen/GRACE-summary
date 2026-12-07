"""Package the B3 test-only worker with the frozen Kaggle runtime contract."""
import base64, hashlib, json
from pathlib import Path

R=Path(__file__).resolve().parents[1]
REL=R/'Runs-management/b3_verified_patch_v1/test_release_20261109_v1'
BASE=R/'Runs-management/b3_lznt_linuxfix_20261109/b3_dual/code'
DEST=REL/'kaggle_kernel'
FILES={
 'grace_runtime_contract.py':REL/'worker/grace_runtime_contract.py',
 'b3_native_runtime.py':REL/'worker/b3_native_runtime.py',
 'inference_runtime_lock.json':BASE/'inference_runtime_lock.json',
 'b3_test_runtime.py':R/'scripts/b3_test_runtime.py',
 'kaggle_inference_test.py':REL/'worker/kaggle_inference_test.py',
}
def src(s): return s.splitlines(keepends=True)
def main():
 manifest=json.loads((REL/'test_release_manifest.json').read_text(encoding='utf-8'))
 msha=(REL/'test_release_manifest.sha256').read_text(encoding='ascii').split()[0]
 embeds={n:base64.b64encode(p.read_bytes()).decode('ascii') for n,p in FILES.items()}
 code1="""from pathlib import Path
import base64, hashlib, json, os, sys, zipfile, shutil, subprocess, time, platform
from datetime import datetime, timezone
WORK=Path('/kaggle/working'); WORK.mkdir(exist_ok=True)
SESSION_STARTED=time.time()
for name, encoded in EMBEDS.items(): (WORK/name).write_bytes(base64.b64decode(encoded))
sys.path.insert(0,str(WORK))
""".replace('EMBEDS',repr(embeds))
 code2=f"""import glob, os, json, hashlib
from pathlib import Path
from grace_runtime_contract import load_contract, assert_runtime, digest, command
RUNTIME=load_contract()
EXPECTED_MANIFEST_SHA256={msha!r}
inputs=[Path(p) for p in glob.glob('/kaggle/input/*')]
manifest_candidates=[p/'test_release_manifest.json' for p in inputs if (p/'test_release_manifest.json').is_file()]
member_roots=[p/'kaggle_input' for p in inputs if (p/'kaggle_input').is_dir()]
model_candidates=list(Path('/kaggle/input').rglob(RUNTIME['model']['filename']))
if len(manifest_candidates)!=1 or len(member_roots)!=1 or len(model_candidates)!=1: raise RuntimeError('Expected one private test release and pinned model dataset')
MANIFEST_PATH, INPUT_DIR, MODEL_PATH=manifest_candidates[0],member_roots[0],model_candidates[0]
if hashlib.sha256(MANIFEST_PATH.read_bytes()).hexdigest()!=EXPECTED_MANIFEST_SHA256: raise RuntimeError('Test release manifest checksum mismatch')
if hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()!=RUNTIME['model']['sha256']: raise RuntimeError('Model checkpoint checksum mismatch')
from b3_test_runtime import load_manifest, read_input_directory, validate_members, read_dataset_rows, load_threshold
ROOT=load_manifest(MANIFEST_PATH,EXPECTED_MANIFEST_SHA256)
if hashlib.sha256(Path('/kaggle/working/kaggle_inference_test.py').read_bytes()).hexdigest()!=ROOT['test_worker_sha256']: raise RuntimeError('Test worker source hash mismatch')
MEMBERS=validate_members(read_input_directory(INPUT_DIR),ROOT)
if hashlib.sha256(MEMBERS[ROOT['runtime_lock_member']]).hexdigest()!=ROOT['runtime_lock_sha256']: raise RuntimeError('Runtime contract hash mismatch')
if ROOT['runtime_lock_sha256']!=hashlib.sha256(Path('/kaggle/working/inference_runtime_lock.json').read_bytes()).hexdigest(): raise RuntimeError('Notebook/runtime lock differs from release lock')
for ds in ('devign','reveal'):
 rows=read_dataset_rows(MEMBERS,ROOT,ds)
 tau=load_threshold(ROOT,MEMBERS,ds)
 print(f'Preflight {{ds}}: n={{len(rows)}} threshold={{tau}}')
gpu=command(['nvidia-smi','--query-gpu=index,uuid,name,memory.free,memory.total,driver_version','--format=csv,noheader'])
if len([x for x in gpu.splitlines() if x.strip()])!=RUNTIME['gpu']['device_count'] or any('T4' not in x for x in gpu.splitlines()): raise RuntimeError('Runtime contract requires 2x Tesla T4')
"""
 code3="""import importlib.metadata, sys, urllib.request, shutil, os
build=RUNTIME['build']
os.environ['CMAKE_ARGS']=(f"-DGGML_CUDA={'on' if build['GGML_CUDA'] else 'off'}" f" -DCMAKE_CUDA_ARCHITECTURES={build['CMAKE_CUDA_ARCHITECTURES']}" f" -DCMAKE_LIBRARY_PATH={build['CMAKE_LIBRARY_PATH']}")
for key in ('CMAKE_BUILD_PARALLEL_LEVEL','FORCE_CMAKE'): os.environ[key]=build[key]
packages=[f'{n}=={v}' for n,v in RUNTIME['packages'].items() if n!=RUNTIME['backend_source']['name']]
packages += ['typing-extensions>=4.5.0','diskcache>=5.6.1','jinja2>=2.11.3']
diag=Path('/kaggle/working/grace_diagnostics'); diag.mkdir(exist_ok=True)
with (diag/'install_dependencies.log').open('w',encoding='utf-8') as log:
 subprocess.run([sys.executable,'-m','pip','install','--no-cache-dir',*packages],check=True,stdout=log,stderr=subprocess.STDOUT)
source=RUNTIME['backend_source']
with urllib.request.urlopen(f"https://pypi.org/pypi/{source['name']}/{source['version']}/json",timeout=60) as response: meta=json.load(response)
artifact=next(x for x in meta['urls'] if x['filename']==source['sdist_filename'])
if artifact['digests']['sha256']!=source['sdist_sha256']: raise RuntimeError('llama.cpp source registry hash mismatch')
archive=Path('/kaggle/working')/source['sdist_filename']
with urllib.request.urlopen(artifact['url'],timeout=120) as response, archive.open('wb') as target: shutil.copyfileobj(response,target)
if digest(archive)!=source['sdist_sha256']: raise RuntimeError('llama.cpp source archive hash mismatch')
with (diag/'install_llama_cuda.log').open('w',encoding='utf-8') as log:
 subprocess.run([sys.executable,'-m','pip','install','-v','--no-cache-dir','--no-deps','--force-reinstall',str(archive)],check=True,stdout=log,stderr=subprocess.STDOUT)
assert_runtime(RUNTIME)
"""
 code4="""assert_runtime(RUNTIME)
import llama_cpp
assert llama_cpp.llama_supports_gpu_offload(), 'Locked CUDA backend is unavailable'
print('Locked package versions:', {n:importlib.metadata.version(n) for n in RUNTIME['packages']})
print(command(['nvidia-smi','--query-gpu=index,uuid,name,memory.free,memory.total,driver_version','--format=csv,noheader']))
"""
 code5="""import os, sys, time, subprocess
OUT=Path('/kaggle/working/b3_test_release_20261109')
if OUT.exists(): raise RuntimeError('Existing output requires verified resume; refusing overwrite')
env=os.environ.copy()
env.update(B3_TEST_MANIFEST_PATH=str(MANIFEST_PATH),B3_TEST_MANIFEST_SHA256=EXPECTED_MANIFEST_SHA256,B3_TEST_INPUT_DIR=str(INPUT_DIR))
status=OUT/'status.json'
cmd=[sys.executable,'/kaggle/working/kaggle_inference_test.py','--model',str(MODEL_PATH),'--seed','42','--arm','B3',
 '--expected-model-sha256',RUNTIME['model']['sha256'],'--model-revision','local-input','--gpu-layers','-1',
 '--deadline-epoch',str(SESSION_STARTED+9*3600),'--checkpoint-reserve-seconds','300','--status',str(status),
 '--run','devign','test','devign',str(OUT/'seed_42/devign/test'),
 '--run','reveal','test','reveal',str(OUT/'seed_42/reveal/test')]
subprocess.run(cmd,check=True,env=env)
"""
 cells=[
  {'cell_type':'markdown','metadata':{},'source':['# B3 verified-patch v1 — test-only Devign + REVEAL\n','Account: `lznt123`. Test labels remain local. No test metrics are computed in Kaggle.']},
  {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':src(code1)},
  {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':src(code2)},
  {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':src(code3)},
  {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':src(code4)},
  {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':src(code5)},
 ]
 nb={'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.13.0'}},'nbformat':4,'nbformat_minor':5}
 DEST.mkdir(parents=True,exist_ok=True)
 (DEST/'notebook.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 meta={'id':'lznt123/grace-b3-new-test-20261109-v1','title':'grace-b3-new-test-20261109-v1','code_file':'notebook.ipynb','language':'python','kernel_type':'notebook','is_private':True,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','session_timeout_seconds':32400,'competition_sources':[],'dataset_sources':['lznt123/grace-b3-test-release-20261109-v1'],'kernel_sources':['lznt123/qwen3coder30b-prepare-notebook']}
 (DEST/'kernel-metadata.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
 stage=REL/'kaggle_dataset'; stage.mkdir(exist_ok=True)
 for name in ('test_release_manifest.json','test_release_manifest.sha256','kaggle_input.zip'):
  (stage/name).write_bytes((REL/name).read_bytes())
 inventory={name:{'path':str(p.relative_to(R)).replace('\\','/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for name,p in FILES.items()}
 for name,p in {'notebook':DEST/'notebook.ipynb','kernel_metadata':DEST/'kernel-metadata.json','test_release_manifest':REL/'test_release_manifest.json','test_input_archive':REL/'kaggle_input.zip'}.items():
  inventory[name]={'path':str(p.relative_to(R)).replace('\\','/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 execution={'schema':'grace_b3_test_execution_manifest_v1','account':'lznt123','kernel_id':meta['id'],'status':'LOCAL_PACKAGE_READY_REMOTE_RUNTIME_PENDING','runtime_contract_sha256':manifest['runtime_contract_sha256'],'files':inventory}
 raw=(json.dumps(execution,indent=2)+'\n').encode('utf-8')
 (REL/'execution_manifest.json').write_bytes(raw)
 (REL/'execution_manifest.sha256').write_text(hashlib.sha256(raw).hexdigest()+'  execution_manifest.json\n',encoding='ascii')
 print(json.dumps({'notebook':str((DEST/'notebook.ipynb').relative_to(R)),'notebook_sha256':hashlib.sha256((DEST/'notebook.ipynb').read_bytes()).hexdigest(),'metadata':meta},indent=2))
if __name__=='__main__': main()

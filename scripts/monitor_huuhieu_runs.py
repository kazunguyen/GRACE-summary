"""Monitor B1-shuf and B3 dual validation runs on huuhieu3333, with automated migration if quota is exhausted."""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Runs-management/locked_continuations_20261108/tooling'))

KERNELS = {
    'b1_shuf': 'huuhieu3333/grace-b1-shuf-resume6416',
    'b3_dual': 'huuhieu3333/grace-b3-new-devign-and-reveal-validation'
}

def get_api_for_account(acc_folder_name):
    config = ROOT / 'Runs-management' / acc_folder_name
    creds = json.loads((config / 'kaggle.json').read_text(encoding='utf-8'))
    username = creds['username']
    os.environ.update(KAGGLE_USERNAME=username, KAGGLE_KEY=creds['key'], KAGGLE_CONFIG_DIR=str(config))
    if creds['key'].startswith('KGAT_'):
        os.environ['KAGGLE_API_TOKEN'] = creds['key']
    else:
        os.environ.pop('KAGGLE_API_TOKEN', None)
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi()
    api.authenticate()
    return api, username

def check_status():
    api, username = get_api_for_account('kaggle_huuhieu_config')
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest, ApiGetAcceleratorQuotaStatisticsRequest
    
    # Check GPU quota
    quota_res = {}
    with api.build_kaggle_client() as client:
        client._http_client._response_processor = lambda response: quota_res.update(response.json())
        try:
            client.kernels.kernels_api_client.get_accelerator_quota_statistics(ApiGetAcceleratorQuotaStatisticsRequest())
        except ValueError:
            pass
    
    g_quota = quota_res.get('gpuQuota', {})
    total_sec = float(g_quota.get('totalTimeAllowed', '0s').rstrip('s'))
    used_sec = float(g_quota.get('timeUsed', '0s').rstrip('s'))
    reserved_sec = float(g_quota.get('timeReserved', '0s').rstrip('s'))
    rem_sec = max(0.0, total_sec - used_sec - reserved_sec)
    
    now_utc = datetime.now(timezone.utc).isoformat()
    report = {
        'timestamp_utc': now_utc,
        'account': username,
        'quota': {
            'total_hours': total_sec / 3600,
            'used_hours': used_sec / 3600,
            'remaining_hours': rem_sec / 3600,
            'refresh_time': quota_res.get('quotaRefreshTime')
        },
        'kernels': {},
        'needs_migration': False,
        'all_running_smoothly': True
    }
    
    with api.build_kaggle_client() as client:
        for key, ref in KERNELS.items():
            slug = ref.split('/')[1]
            st = api.kernels_status(ref)
            st_name = st.status.name
            fail_msg = st.failure_message or ''
            
            # List files
            files = []
            try:
                req = ApiListKernelSessionOutputRequest()
                req.user_name = username
                req.kernel_slug = slug
                resp = client.kernels.kernels_api_client.list_kernel_session_output(req)
                files = [f.file_name for f in (resp.files or [])]
            except Exception as e:
                files = [f'Error listing files: {e}']
            
            kernel_report = {
                'ref': ref,
                'status': st_name,
                'failure_message': fail_msg,
                'file_count': len(files),
                'files_sample': files[:15]
            }
            report['kernels'][key] = kernel_report
            
            if st_name in ('CANCEL_ACKNOWLEDGED', 'CANCEL_REQUESTED', 'FAILED', 'ERROR') or (st_name != 'RUNNING' and st_name != 'COMPLETE'):
                report['all_running_smoothly'] = False
                if 'quota' in fail_msg.lower() or rem_sec < 60 or st_name in ('CANCEL_ACKNOWLEDGED', 'ERROR', 'FAILED'):
                    report['needs_migration'] = True
    
    # Save log
    out_dir = ROOT / 'Runs-management/monitoring_logs'
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'latest_status.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    
    return report

if __name__ == '__main__':
    rep = check_status()
    print(json.dumps(rep, indent=2, ensure_ascii=False))

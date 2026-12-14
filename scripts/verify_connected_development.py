"""Audit the current exposure-only prototype, keeping historical failures."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/connected-development'
source=hashlib.sha256((ROOT/'src/connected_anatomy.py').read_bytes()).hexdigest()
names=('guarded-exposure-yaw-0-nogrip-False','guarded-exposure-yaw-0-nogrip-True',
    'guarded-exposure-yaw-0-nogrip-False-stop-2.0')
reports={n:json.loads((OUT/(n+'.json')).read_text(encoding='utf-8')) for n in names}
for n,r in reports.items():
    assert r['connected_source_sha256']==source
    assert r['total_tool_attachment_constraints']==0 and r['removed_spring_edges']==0 and r['base_connected_to_distal']
    assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
    assert r['max_stopped_grip_torque_delta']==r['max_stopped_edge_count_delta']==0
assert reports[names[0]]['exposure_success']
assert reports[names[1]]['stop_reason']=='grasp_not_established' and not reports[names[1]]['exposure_success']
assert reports[names[2]]['stop_reason']=='scripted_connected_operator_stop' and not reports[names[2]]['exposure_success']
status={'integrity_verified':True,'current_source_sha256':source,'current_positive_tasks':'1/1 nominal only',
    'current_controls':'2/2 no-grip and scripted stop; both-arm targets/torque/topology held',
    'historical_exposure_only':'2/3 development geometries; minus18 grasp_lost',
    'historical_stop_injection':'failed: stop_at was ignored; preserved',
    'gui_verified':False,'scope':'Coupled uncalibrated ribbon; no complete surgical phase or independent anatomical validation'}
(OUT/'status.json').write_text(json.dumps(status,indent=2),encoding='utf-8');print(json.dumps(status,indent=2))

"""Audit the frozen port prototype; task success and guards remain separate."""
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/access-development'
sources={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in ('port_exposure.py','access_ports.py')}
connected_hash=hashlib.sha256((ROOT/'src/connected_anatomy.py').read_bytes()).hexdigest()
historical=json.loads((ROOT/'results/operative-v3/manifest-regression.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest()==digest for n,digest in historical['sources'].items())
reports=[]
for path in sorted(OUT.glob('entry-ray-*.json')):
    r=json.loads(path.read_text(encoding='utf-8'))
    assert r['port_source_sha256']==sources['port_exposure.py']
    assert r['port_geometry_sha256']==sources['access_ports.py']
    assert r['connected_source_sha256']==connected_hash
    assert r['total_tool_attachment_constraints']==0 and r['removed_spring_edges']==0 and r['base_connected_to_distal']
    assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
    assert r['max_stopped_grip_torque_delta']==r['max_stopped_edge_count_delta']==0
    assert r['mode']=='DIRECT' and r['camera_access_ready']
    for event in r['constrained_camera_events']:
        entry=np.array(event['entry_m']);eye=np.array(event['eye_m']);target=np.array(event['target_m'])
        direction=entry-target;length=np.linalg.norm(direction)
        assert np.linalg.norm(np.cross(eye-target,direction))/length<1e-8
        assert 0<np.dot(eye-target,direction)/length<length
        assert abs(direction[2])/length>=np.cos(np.deg2rad(20))
    reason=r['stop_reason']
    if '-offset-0.008-' in path.name:expected='shaft_outside_access_port'
    elif '-stop-2.0.' in path.name:expected='scripted_connected_operator_stop'
    elif '-nogrip-True-' in path.name:expected='grasp_not_established'
    else:expected=None
    passed=(r['exposure_success'] and r['minimum_port_clearance_mm']>=0 and r['peak_access_port_normal_n']<=.01) if expected is None else (not r['exposure_success'] and reason==expected)
    reports.append({'report':path.name,'expectation':'exposure' if expected is None else expected,
        'passed':bool(passed),'exposure_success':r['exposure_success'],'stop_reason':reason,
        'minimum_port_clearance_mm':r['minimum_port_clearance_mm']})
assert len(reports)==5,'Wait for all five writers'
geometry=json.loads((ROOT/'results/access-geometry/report.json').read_text(encoding='utf-8'))
assert geometry['all_passed'] and geometry['sources']['access_ports.py']==sources['access_ports.py']
status={'integrity_verified':True,'all_expectations_passed':all(r['passed'] for r in reports),
    'cases':reports,'sources':sources,'physical_geometry_controls':'3/3 center passage, two rim obstructions',
    'connected_source_sha256':connected_hash,'historical_base_sources_unchanged':True,
    'scope':'Rigid collars and constrained virtual camera ray. No full abdominal wall, valve, insufflation, ECM or anatomical calibration.'}
(OUT/'status.json').write_text(json.dumps(status,indent=2),encoding='utf-8');print(json.dumps(status,indent=2))

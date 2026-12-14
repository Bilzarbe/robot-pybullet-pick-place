"""Audit frozen integrated trials separately from initial invalid diagnostics."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/workspace-development'
paths=sorted(OUT.glob('frozen-*.json'))+sorted(OUT.glob('independent-*.json'))
assert len(paths)==8,'Wait for all eight reports and writers'
groups={g:{'passed':0,'count':0,'failed':[]} for g in ('regression','independent','controls')}
cases=[];sources=None
for path in paths:
    r=json.loads(path.read_text(encoding='utf-8'));frozen=r['frozen_sources']
    assert all(hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest()==digest for n,digest in frozen.items())
    if sources is None:sources=frozen
    assert frozen==sources
    assert r['mode']=='DIRECT' and r['total_tool_attachment_constraints']==0
    assert r['removed_spring_edges']==0 and r['base_connected_to_distal']
    assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
    assert r['max_stopped_edge_count_delta']==r['max_stopped_grip_torque_delta']==r['scope_max_stopped_command_delta']==0
    if 'nogrip-True' in path.name:
        group='controls';passed=not r['exposure_success'] and r['stop_reason']=='grasp_not_established'
    elif 'stop-2.0' in path.name:
        group='controls';passed=not r['exposure_success'] and r['stop_reason']=='scripted_connected_operator_stop'
    else:
        group='independent' if path.name.startswith('independent') else 'regression'
        passed=r['exposure_success'] and r['final_bilateral_grasp'] and r['state']=='COMPLETED'
    if r['exposure_success']:
        assert r['peak_wall_normal_n']<=.01 and r['peak_valve_normal_n']<=.01
        assert r['peak_normal_contact_sum_n']<=r['config']['normal_force_limit_n']
        assert r['peak_resultant_contact_force_n']<=r['config']['force_limit_n']
        assert r['peak_axial_tensile_strain']<=r['config']['strain_limit']
        assert min(r['connected_hold_exposure'])>=.8 and r['minimum_port_clearance_mm']>=0
    assert r['workspace_samples']
    groups[group]['count']+=1;groups[group]['passed']+=int(passed)
    if not passed:groups[group]['failed'].append(path.name)
    cases.append({'report':path.name,'passed':bool(passed),'exposure_success':r['exposure_success'],
        'stop_reason':r['stop_reason'],'wall_peak_n':r['peak_wall_normal_n'],'valve_peak_n':r['peak_valve_normal_n']})
component=json.loads((ROOT/'results/workspace-components/report.json').read_text(encoding='utf-8'))
assert component['source_sha256']==sources['workspace_mechanics.py'] and component['all_passed']
status={'integrity_verified':True,'all_expectations_passed':all(c['passed'] for c in cases),
    'groups':groups,'component_checks':'5/5 isolated mechanical checks','sources':sources,'cases':cases,
    'initial_reports_excluded':'See execution-notes.json; edited shared source during first diagnostic writers',
    'scope':'Rigid engineered cavity, passive leaflet surrogates, motorized camera with original three-axis mechanism. No calibrated abdomen, leak validation, OEM ECM, GUI or complete appendectomy.'}
(OUT/'status.json').write_text(json.dumps(status,indent=2),encoding='utf-8');print(json.dumps(status,indent=2))

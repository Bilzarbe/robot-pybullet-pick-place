"""Audit matrix and collision fixtures only after all writers have finished."""
import json
from validate_workspace_v2 import ROOT,OUT,hashes,check
manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'));assert hashes()==manifest['sources']
groups={g:{'count':0,'passed':0,'failed':[]} for g in ('regression','new','controls')};cases=[]
for spec in manifest['cases']:
    path=OUT/(spec['name']+'.json');assert path.exists(),'Missing '+spec['name']
    r=json.loads(path.read_text(encoding='utf-8'));assert r['sources']==manifest['sources'] and r['validation_spec']==spec
    passed=check(r,spec);assert passed==r['validation_passed']
    # A force/strain alarm under an optical fault is not successful optical
    # abstention, even if the basic runner recorded a terminal stop.
    if spec['expectation']=='occlusion':
        passed=bool(passed and r['stop_reason'] in ('no_feasible_gentle_exposure','gentle_exposure_budget'))
    assert r['mode']=='DIRECT' and r['removed_spring_edges']==0 and r['total_tool_attachment_constraints']==0
    if r['exposure_success']:
        assert r['peak_axial_tensile_strain']<=r['config']['strain_limit']
        assert r['peak_resultant_contact_force_n']<=r['config']['force_limit_n']
        assert r['peak_normal_contact_sum_n']<=r['config']['normal_force_limit_n']
        assert r['minimum_port_clearance_mm']>=0 and min(r['connected_hold_exposure'])>=.8
        assert r['peak_wall_normal_n']<=.01 and r['peak_valve_normal_n']<=.01
    group=groups[spec['group']];group['count']+=1;group['passed']+=int(passed)
    if not passed:group['failed'].append(spec['name'])
    cases.append({'name':spec['name'],'passed':passed,'exposure_success':r['exposure_success'],'stop_reason':r['stop_reason']})
fixtures={}
for name in ('housing-insertion','housing-tissue','housing-instrument-near-tool'):
    r=json.loads((ROOT/'results/access-roundtrip'/(name+'.json')).read_text(encoding='utf-8'))
    assert all(__import__('hashlib').sha256((ROOT/'src'/n).read_bytes()).hexdigest()==digest for n,digest in r['source_hashes'].items())
    passed=r['all_passed'] if 'all_passed' in r else r['passed']
    assert passed
    if 'scope_command_delta' in r:assert r['scope_command_delta']==r['first_arm_command_delta']==r['second_arm_command_delta']==0
    fixtures[name]=passed
status={'integrity_verified':True,'all_expectations_passed':all(c['passed'] for c in cases),
    'groups':groups,'cases':cases,'fixtures':fixtures,'sources':manifest['sources'],
    'legacy_collision_coverage_gap':'housing-instrument.json did not produce native contact at shaft height; the native PSM collision mesh does not cover the whole visual shaft. Only the added near-tool contact fixture passes.',
    'note':'Actuated cylindrical probe roundtrip is not full PSM insertion; contact alarms are reactive and can hold a target against tissue after STOP. No clinical safety claim.'}
(OUT/'status.json').write_text(json.dumps(status,indent=2),encoding='utf-8');print(json.dumps({k:status[k] for k in ('integrity_verified','all_expectations_passed','groups','fixtures')},indent=2))

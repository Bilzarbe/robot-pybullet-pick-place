"""Audit derived-shaft scene evidence, preserving model and fixture limitations."""
import hashlib,json
from validate_workspace_v3 import ROOT,OUT,hashes,check
manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'));assert hashes()==manifest['sources']
groups={g:{'count':0,'passed':0,'failed':[]} for g in ('regression','new','controls')};cases=[]
for spec in manifest['cases']:
    path=OUT/(spec['name']+'.json');assert path.exists(),'Wait for writer '+spec['name']
    r=json.loads(path.read_text(encoding='utf-8'));assert r['sources']==manifest['sources'] and r['validation_spec']==spec
    passed=check(r,spec)
    if spec['expectation']=='occlusion':passed=bool(passed and r['stop_reason'] in ('no_feasible_gentle_exposure','gentle_exposure_budget'))
    assert passed==r['validation_passed']
    assert r['mode']=='DIRECT' and r['actual_model_loads']==['assets/psm_shaft/psm.urdf']*2
    assert r['shaft_urdf_sha256']==manifest['sources']['assets/psm_shaft/psm.urdf']
    assert r['removed_spring_edges']==0 and r['base_connected_to_distal'] and r['total_tool_attachment_constraints']==0
    assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==r['max_stopped_grip_torque_delta']==r['scope_max_stopped_command_delta']==0
    if r['exposure_success']:
        assert r['peak_normal_contact_sum_n']<=r['config']['normal_force_limit_n']
        assert r['peak_resultant_contact_force_n']<=r['config']['force_limit_n']
        assert r['peak_axial_tensile_strain']<=r['config']['strain_limit']
        assert min(r['connected_hold_exposure'])>=.8 and r['minimum_port_clearance_mm']>=0
        assert r['peak_wall_normal_n']<=.01 and r['peak_valve_normal_n']<=.01 and r['peak_scope_tissue_normal_n']<=.002
    g=groups[spec['group']];g['count']+=1;g['passed']+=int(passed)
    if not passed:g['failed'].append(spec['name'])
    cases.append({'name':spec['name'],'passed':passed,'exposure_success':r['exposure_success'],'stop_reason':r['stop_reason']})
model=manifest['sources']['assets/psm_shaft/psm.urdf']
contact=json.loads((ROOT/'results/access-roundtrip/housing-instrument-shaft.json').read_text(encoding='utf-8'))
assert contact['passed'] and contact['stop_reason']=='camera_instrument_contact' and contact['shaft_model_sha256']==model
assert contact['scope_command_delta']==contact['first_arm_command_delta']==contact['second_arm_command_delta']==0
tissue=json.loads((ROOT/'results/access-roundtrip/housing-tissue-shaft.json').read_text(encoding='utf-8'))
assert tissue['passed'] and tissue['stop_reason']=='camera_tissue_contact' and tissue['shaft_model_sha256']==model
assert tissue['scope_command_delta']==tissue['first_arm_command_delta']==tissue['second_arm_command_delta']==0
axial=json.loads((ROOT/'results/psm-axial-access/report-supervised-path.json').read_text(encoding='utf-8'))
assert axial['all_passed'] and axial['urdf_sha256']==model
assert axial['cases'][1]['stopped_hold_steps']==250 and axial['cases'][1]['stopped_command_delta']==0
assert axial['cases'][0]['minimum_shaft_clearance_mm']>=0
assert axial['fixture_script_sha256']==hashlib.sha256((ROOT/'scripts/validate_psm_axial_access.py').read_bytes()).hexdigest()
dynamics=json.loads((ROOT/'results/psm-axial-access/dynamics.json').read_text(encoding='utf-8'))
assert dynamics['models'][1]['sha256']==model
provenance=json.loads((ROOT/'assets/psm_shaft/PROVENANCE.json').read_text(encoding='utf-8'))
assert provenance['derived_urdf_sha256']==model
assert hashlib.sha256((ROOT/'assets/dvrk_psm/psm.urdf').read_bytes()).hexdigest()==provenance['upstream_urdf_sha256']
status={'integrity_verified':True,'all_expectations_passed':all(c['passed'] for c in cases),
    'groups':groups,'cases':cases,'sources':manifest['sources'],
    'shaft_contact_fault_verified':True,'tissue_contact_fault_verified':True,'axial_fixture_positive_and_offset_verified':True,
    'limitations':['Axial entry is 40 mm below RCM; no pivot/docking validation.',
        'Withdrawal requires scripted supervised valve opening; passive withdrawal jam preserved.',
        'Offset collision peaked around 110 N with inherited actuator limits; reactive stop is not force safety.',
        'Bullet-computed transverse inertia changed with added shape despite retaining declared URDF values.',
        'No anatomy calibration, GUI, perception or full surgical procedure.']}
(OUT/'status.json').write_text(json.dumps(status,indent=2),encoding='utf-8')
print(json.dumps({k:status[k] for k in ('integrity_verified','all_expectations_passed','groups','shaft_contact_fault_verified','axial_fixture_positive_and_offset_verified')},indent=2))

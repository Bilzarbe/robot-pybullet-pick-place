"""Audit complete reports after all matrix writers have terminated."""
import json,sys
from collections import Counter
from validate_operative_v4 import ROOT,OUT,hashes,passed

def main():
    manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
    assert hashes()==manifest['sources'],'Current sources differ from the frozen matrix'
    groups={g:{'completed':0,'passed':0,'failed':[]} for g in ('regression','new','controls')}
    cases={};missing=[]
    for spec in manifest['cases']:
        path=OUT/(spec['name']+'.json')
        if not path.exists():missing.append(spec['name']);continue
        r=json.loads(path.read_text(encoding='utf-8'))
        assert r['sources']==manifest['sources'] and r['validation_spec']==spec
        assert r['mode']=='DIRECT' and r['physics_hz']==1000
        assert r['total_tool_attachment_constraints']==0
        assert r['review_max_command_delta']==r['review_max_edge_count_delta']==0
        assert r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
        assert r['max_stopped_grip_torque_delta']==r['max_stopped_edge_count_delta']==0
        assert passed(r,spec)==r['validation_passed']
        if r['success']:
            assert r['peak_normal_contact_sum_n']<=r['config']['normal_force_limit_n']
            assert r['peak_resultant_contact_force_n']<=r['config']['force_limit_n']
            assert r['peak_axial_tensile_strain']<=r['config']['strain_limit']
            assert r['peak_core_contact_penetration_mm']<=.4
            assert r['minimum_cut_site_exposure']>=.8 and r['minimum_cut_context']>=.4
            assert r['peak_blade_normal_sum_n']<=r['blade_normal_limit_n']
            assert r['peak_blade_resultant_n']<=r['blade_resultant_limit_n']
        reviews=[e for e in r['recovery_events'] if e['kind']=='partial_bridge_review']
        accepted=[e for e in r['recovery_events'] if e.get('accepted')]
        if r['success'] and reviews:assert len(accepted)==len(reviews) and all(all(e['checks'].values()) for e in accepted)
        group=groups[spec['group']];group['completed']+=1;group['passed']+=int(r['validation_passed'])
        if not r['validation_passed']:group['failed'].append(spec['name'])
        cases[spec['name']]={k:r[k] for k in ('success','state','stop_reason','removed_spring_edges',
            'validation_passed','wall_seconds','final_bilateral_grasp','minimum_cut_site_exposure','minimum_cut_context')}
        cases[spec['name']]['review_count']=len(reviews)
    status={'integrity_verified':not missing,'completed_cases':len(cases),'expected_cases':len(manifest['cases']),
        'all_expectations_passed':not missing and all(r['validation_passed'] for r in cases.values()),
        'groups':groups,'missing':missing,'sources':manifest['sources'],'cases':cases,
        'scope':'Isolated hybrid-phantom exposure and division; no vascular, stump, access or bag validation'}
    (OUT/'status.json').write_text(json.dumps(status,indent=2),encoding='utf-8')
    print(json.dumps({k:status[k] for k in ('integrity_verified','all_expectations_passed','completed_cases','groups','missing')},indent=2))
    return 0 if status['integrity_verified'] else 1

if __name__=='__main__':raise SystemExit(main())

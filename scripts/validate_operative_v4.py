"""Immutable v4 matrix: disjoint writers, explicit scripted recovery consent."""
import argparse,hashlib,json,random,sys
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from supervised_bridge import SupervisedBridge
from contact_stable_division import TissueConfig,Scenario

SOURCE_NAMES=('bridge_division.py','supervised_bridge.py','contact_stable_division.py',
 'observed_division.py','robust_division.py','adaptive_access.py','tracking_division.py',
 'planned_coordination.py','coordinated_exposure.py','synthetic_division.py',
 'bimanual_exposure.py','adaptive_exposure.py','synthetic_appendix.py','dvrk_pick_place.py')
OUT=ROOT/'results/operative-v4'
def hashes():return {n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in SOURCE_NAMES}

def freeze():
    cases=[]
    for group in ('regression','new','controls'):
        old=json.loads((ROOT/'results/operative-v3'/f'manifest-{group}.json').read_text(encoding='utf-8'))
        for item in old['cases']:
            if group=='new' and item['name'] not in ('unseen-05','unseen-06'):continue
            spec=dict(item);spec['name']='v3-'+item['name']
            spec['group']='regression' if group!='controls' else 'controls'
            spec['parameters']={**item['parameters'],'recovery_action':'authorize'}
            cases.append(spec)
    # Fresh geometries generated only after the physical source freeze.
    rng=random.Random(631904)
    for i in range(6):
        scenario=Scenario(yaw_deg=rng.uniform(-24,24),translate_x_m=rng.uniform(-.0014,.0014),
            translate_y_m=rng.uniform(-.0014,.0014),target_along_m=rng.uniform(-.002,.002),
            target_across_m=rng.uniform(-.0006,.0006),protected_side=rng.choice((-1,1)),
            camera_offset_x_m=rng.uniform(-.005,.005),camera_offset_y_m=rng.uniform(-.005,.005))
        cfg=TissueConfig(spring_n_per_m=rng.uniform(1.65,1.95),mass_kg=rng.uniform(.00095,.00105))
        cases.append({'name':f'new-{i+1:02d}','group':'new','scene':'division','config':asdict(cfg),
            'scenario':asdict(scenario),'parameters':{'recovery_action':'authorize'},'expectation':'task'})
    base=next(c for c in cases if c['name']=='v3-unseen-05')
    for action in ('withhold','stop'):
        cases.append({**base,'name':'review-'+action,'group':'controls',
            'parameters':{'recovery_action':action},'expectation':'review-'+action})
    return {'created_utc':datetime.now(timezone.utc).isoformat(),'seed':631904,'sources':hashes(),
        'note':'Twelve selected regressions, six fresh geometries, twelve controls; v3 is preserved. Eight other v3 holdouts are not revalidated here.',
        'cases':cases}

def passed(r,spec):
    common=(r['total_tool_attachment_constraints']==0 and r['max_stopped_command_delta']==0
        and r['working_max_stopped_command_delta']==0 and r['max_stopped_grip_torque_delta']==0
        and r['max_stopped_edge_count_delta']==0 and r['review_max_command_delta']==0
        and r['review_max_edge_count_delta']==0)
    expectation=spec['expectation']
    keys=[tuple(k) for e in r['division_events'] for k in e['removed_edge_keys']]
    common &= len(keys)==len(set(keys)) and set(keys)<={tuple(k) for k in r['authorized_edge_keys']}
    common &= all(e['tip_to_local_target_mm']<=1.5 and e['farthest_removed_link_midpoint_mm']<=3.5
        for e in r['division_events'])
    if expectation=='task':
        return bool(common and r['success'] and r['state']=='COMPLETED' and r['final_bilateral_grasp']
            and r['removed_spring_edges']==40 and not r['base_connected_to_distal']
            and r['final_seam_gap_mm']-r['initial_seam_gap_mm']>2
            and len(r['work_events'])==2 and all(e['contact_steps']>=70 for e in r['work_events']))
    if expectation=='wait':
        return bool(common and r['state']=='WAITING_AUTHORIZATION' and r['trajectory_command_steps']==0
            and r['working_trajectory_command_steps']==0 and not keys and r['base_connected_to_distal'])
    common &= not r['success'] and r['state']=='STOPPED'
    if expectation.startswith('review-'):
        reason='recovery_not_authorized' if expectation=='review-withhold' else 'operator_stop_during_review_test'
        return bool(common and r['stop_reason']==reason and r['removed_spring_edges']==38
            and r['base_connected_to_distal'] and r['final_bilateral_grasp']
            and any(e['kind']=='partial_bridge_review' for e in r['recovery_events'])
            and not any(e.get('accepted') for e in r['recovery_events']))
    if expectation=='one-pass':
        return bool(common and len(r['division_events'])==1 and 0<len(keys)<=40
            and r['stop_reason']=='scripted_stop_after_first_cut_pass')
    reasons={
        'v3-not-authorized':{'division_not_authorized'},'v3-no-grip':{'grasp_not_established'},
        'v3-dry-cut':{'division_disabled_control'},'v3-stop-before-cut':{'scripted_stop_before_division'},
        'v3-occluded-site':{'bimanual_exposure_lost','working_context_occluded'},
        'v3-blade-force':{'blade_compression_limit'},'v3-outside-domain':{'outside_synthetic_domain'},
        'v3-wrong-zone':{'blade_not_in_division_zone','no_clear_working_path','section_tracking_budget'}}
    return bool(common and not keys and r['base_connected_to_distal'] and r['stop_reason'] in reasons[spec['name']])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze',action='store_true');parser.add_argument('--shard',type=int,choices=(0,1,2))
    parser.add_argument('--case');parser.add_argument('--record',action='store_true');args=parser.parse_args()
    OUT.mkdir(exist_ok=True);path=OUT/'manifest.json'
    if args.freeze:
        if path.exists():raise SystemExit('Manifest already frozen; preserve it')
        path.write_text(json.dumps(freeze(),indent=2),encoding='utf-8')
        print('Frozen 30 cases');return
    manifest=json.loads(path.read_text(encoding='utf-8'))
    assert hashes()==manifest['sources'],'Physical sources differ from frozen manifest'
    selected=[s for i,s in enumerate(manifest['cases']) if (args.shard is None or i%3==args.shard)
        and (not args.case or s['name']==args.case)]
    if not selected:raise SystemExit('No matching case')
    for spec in selected:
        name=spec['name'];out=OUT/(name+('-recording' if args.record else '')+'.json')
        if out.exists():
            old=json.loads(out.read_text(encoding='utf-8'))
            assert old['sources']==manifest['sources'] and old['validation_spec']==spec
            print('Preserved existing '+name,flush=True);continue
        settings={'authorize_division':True,**spec['parameters']}
        scene=SupervisedBridge(TissueConfig(**spec['config']),scenario=Scenario(**spec['scenario']),
            record=args.record,**settings)
        print('START '+name,flush=True)
        try:
            r=scene.run(spec['expectation']!='wait')
            assert hashes()==manifest['sources'],'Sources changed during trial'
            r.update(sources=manifest['sources'],validation_spec=spec,validation_case=name,
                validation_group=spec['group'],validation_passed=passed(r,spec))
            if args.record:
                scene.capture();scene.frames.extend([scene.frames[-1]]*8)
                scene.frames[0].save(OUT/'demo.gif',save_all=True,append_images=scene.frames[1:],duration=100,loop=0)
                scene.frames[-1].save(OUT/'demo.png')
            tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8');tmp.replace(out)
            print(name+': '+('PASS' if r['validation_passed'] else 'FAIL')+' / '+str(r['stop_reason']),flush=True)
        finally:
            if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
            if p.isConnected(scene.client):p.disconnect(scene.client)

if __name__=='__main__':main()

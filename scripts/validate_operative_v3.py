"""Frozen integrated access/division cases and interlocks, preserving failures."""
import argparse,hashlib,json,random,sys
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from contact_stable_division import ContactStableDivision,Scenario,TissueConfig
from adaptive_access import AdaptiveAccess

SOURCE_NAMES=('contact_stable_division.py','observed_division.py','robust_division.py','adaptive_access.py','tracking_division.py','planned_coordination.py','coordinated_exposure.py',
 'synthetic_division.py','bimanual_exposure.py','adaptive_exposure.py','synthetic_appendix.py','dvrk_pick_place.py')
def hashes():return {n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in SOURCE_NAMES}
parser=argparse.ArgumentParser();parser.add_argument('--group',choices=('regression','new','controls','all'),default='all')
parser.add_argument('--case');args=parser.parse_args()
base=TissueConfig()
minus=Scenario(yaw_deg=-18,translate_x_m=-.0015,translate_y_m=-.001,target_along_m=-.0018,
 target_across_m=-.0006,protected_side=1,camera_offset_x_m=.004,camera_offset_y_m=-.004)
cases=[
 ('nominal','regression','division',base,Scenario(),{},'task'),
 ('mirrored','regression','division',base,Scenario(protected_side=1),{},'task'),
 ('minus18','regression','division',TissueConfig(spring_n_per_m=1.9),minus,{'extra_hold_s':2.5},'task'),
 ('plus12','regression','division',TissueConfig(spring_n_per_m=1.75),Scenario(yaw_deg=12,
  translate_x_m=.0007,translate_y_m=-.0006,target_along_m=.001,target_across_m=-.0003,camera_offset_y_m=.004),{},'task'),
 ('not-authorized','controls','division',base,Scenario(),{'authorize_division':False},'no-cut'),
 ('no-grip','controls','division',base,Scenario(),{'no_grip':True},'no-cut'),
 ('dry-cut','controls','division',base,Scenario(),{'dry_cut':True},'no-cut'),
 ('stop-before-cut','controls','division',base,Scenario(),{'stop_before_division':True},'no-cut'),
 ('wrong-zone','controls','division',base,Scenario(),{'blade_offset_m':.008},'no-cut'),
 ('occluded-site','controls','division',base,Scenario(),{'occlude_site':True,'optical_enclosure':True},'no-cut'),
 ('blade-force','controls','division',base,Scenario(),{'blade_normal_limit':.00000001},'no-cut'),
 ('no-movement-authorization','controls','division',base,Scenario(),{},'wait'),
 ('outside-domain','controls','division',base,Scenario(yaw_deg=60),{},'no-cut'),
 ('stop-after-first-pass','controls','division',base,Scenario(),{'stop_after_first_pass':True},'one-pass'),
]
# The six previously independent observations are now regressions.
old=json.loads((ROOT/'results/operative-v2/manifest-new.json').read_text(encoding='utf-8'))
for spec in old['cases']:
 cases.append((spec['name'],'regression','division',TissueConfig(**spec['config']),Scenario(**spec['scenario']),spec['parameters'],'task'))
rng=random.Random(914027)
for i in range(10):
 scenario=Scenario(yaw_deg=rng.uniform(-24,24),translate_x_m=rng.uniform(-.0014,.0014),
  translate_y_m=rng.uniform(-.0014,.0014),target_along_m=rng.uniform(-.002,.002),
  target_across_m=rng.uniform(-.0006,.0006),protected_side=rng.choice((-1,1)),
  camera_offset_x_m=rng.uniform(-.005,.005),camera_offset_y_m=rng.uniform(-.005,.005))
 cfg=TissueConfig(spring_n_per_m=rng.uniform(1.65,1.95),mass_kg=rng.uniform(.00095,.00105))
 cases.append((f'unseen-{i+1:02d}','new','division',cfg,scenario,{},'task'))
out=ROOT/'results/operative-v3';out.mkdir(exist_ok=True)
selected=[c for c in cases if (args.group=='all' or c[1]==args.group) and (not args.case or c[0]==args.case)]
if not selected:parser.error('No matching case')
sources=hashes()
manifest={'seed':914027,'sources':sources,'cases':[{'name':n,'group':g,'scene':kind,'config':asdict(cfg),
 'scenario':asdict(s),'parameters':params,'expectation':expectation} for n,g,kind,cfg,s,params,expectation in selected]}
label=args.case or args.group
for previous_path in out.glob('manifest-*.json'):
 previous=json.loads(previous_path.read_text(encoding='utf-8'))
 if previous['sources']!=sources:raise SystemExit('Existing matrix has different sources; preserve it and create a new revision directory')
 previous_cases={c['name']:c for c in previous['cases']}
 for spec in manifest['cases']:
  if spec['name'] in previous_cases and previous_cases[spec['name']]!=spec:
   raise SystemExit('Existing case conditions differ; preserve the matrix and create a new revision')
(out/f'manifest-{label}.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
summary={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'expected_cases':len(selected),
 'completed':False,'all_passed':False,'sources':sources,'cases':{}}
for name,group,kind,cfg,scenario,parameters,expectation in selected:
 print('OPERATIVE '+name,flush=True)
 settings={'authorize_division':True} if kind=='division' else {}
 settings.update(parameters)
 scene=ContactStableDivision(cfg,scenario=scenario,**settings)
 try:
  r=scene.run(expectation!='wait')
  assert hashes()==sources,'Source changed while running: discard this incomplete group'
  passed=r['total_tool_attachment_constraints']==0
  if expectation=='task':
   passed &= r['success'] and r['state']=='COMPLETED' and r['final_bilateral_grasp'] and len(r['work_events'])==2
   passed &= all(e['contact_steps']>=70 for e in r['work_events'])
   if kind=='division':
    keys=[tuple(k) for e in r['division_events'] for k in e['removed_edge_keys']]
    passed &= r['divided'] and not r['base_connected_to_distal'] and r['removed_spring_edges']==40
    passed &= r['final_seam_gap_mm']-r['initial_seam_gap_mm']>2
    passed &= len(set(keys))==40 and all((a<24)!=(b<24) for a,b in keys)
    passed &= set(keys)=={tuple(k) for k in r['authorized_edge_keys']}
    passed &= all(e['tip_to_local_target_mm']<=1.5 and e['farthest_removed_link_midpoint_mm']<=3.5 for e in r['division_events'])
    passed &= (r['minimum_cut_site_exposure'] is not None and r['minimum_cut_context'] is not None
               and r['minimum_cut_site_exposure']>=.8 and r['minimum_cut_context']>=.4)
  elif expectation=='wait':
   passed &= r['state']=='WAITING_AUTHORIZATION' and r['trajectory_command_steps']==r['working_trajectory_command_steps']==0
   passed &= not r['divided'] and r['removed_spring_edges']==0 and r['base_connected_to_distal']
  else:
   passed &= not r['success'] and r['state']=='STOPPED' and r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
   passed &= r['max_stopped_grip_torque_delta']==0
   passed &= r['max_stopped_edge_count_delta']==0
   if expectation=='no-cut':passed &= not r['divided'] and r['removed_spring_edges']==0 and r['base_connected_to_distal']
   if expectation=='one-pass':passed &= 0<r['removed_spring_edges']<=40 and len(r['division_events'])==1 and r['stop_reason']=='scripted_stop_after_first_cut_pass'
   expected_reasons={
    'not-authorized':{'division_not_authorized'},'no-grip':{'grasp_not_established'},
    'dry-cut':{'division_disabled_control'},'stop-before-cut':{'scripted_stop_before_division'},
    'occluded-site':{'bimanual_exposure_lost','working_context_occluded'},
    'blade-force':{'blade_compression_limit'},'outside-domain':{'outside_synthetic_domain'},
    'wrong-zone':{'blade_not_in_division_zone','no_clear_working_path','section_tracking_budget'}}
   if name in expected_reasons:passed &= r['stop_reason'] in expected_reasons[name]
  r.update(validation_case=name,validation_group=group,scene_kind=kind,expectation=expectation,
           validation_passed=bool(passed),sources=sources)
  (out/(name+'.json')).write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
  fields=('success','state','stop_reason','peak_grip_slip_mm','wall_seconds')
  entry={key:r[key] for key in fields}
  if kind=='division':
   entry.update({key:r[key] for key in ('divided','removed_spring_edges','base_connected_to_distal',
    'minimum_cut_site_exposure','minimum_cut_context','peak_blade_normal_sum_n','initial_seam_gap_mm','final_seam_gap_mm')})
  entry.update(passed=bool(passed),group=group,scene=kind,expectation=expectation,report=name+'.json')
  summary['cases'][name]=entry
 finally:
  if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
  if p.isConnected(scene.client):p.disconnect(scene.client)
 summary['completed']=len(summary['cases'])==len(selected)
 summary['all_passed']=summary['completed'] and all(c['passed'] for c in summary['cases'].values())
 (out/f'summary-{label}.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 print(name+': '+('PASS' if passed else 'FAIL')+' / '+str(r['stop_reason']),flush=True)
raise SystemExit(0 if summary['all_passed'] else 1)

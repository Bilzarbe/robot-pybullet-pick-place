"""Final planned-controller trials; previously observed stress cases are regression."""
import argparse
from datetime import datetime,timezone
import hashlib,json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from planned_coordination import PlannedCoordination
from coordinated_exposure import TissueConfig,Scenario

parser=argparse.ArgumentParser();parser.add_argument('--group',choices=('reference','new','all'),default='all')
args=parser.parse_args()
base=TissueConfig()
minus=Scenario(yaw_deg=-18,translate_x_m=-.0015,translate_y_m=-.001,target_along_m=-.0018,
 target_across_m=-.0006,protected_side=1,camera_offset_x_m=.004,camera_offset_y_m=-.004)
observed=json.loads((ROOT/'results/bimanual-v2/manifest-new.json').read_text(encoding='utf-8'))['cases'][0]
cases=[('nominal','regression',base,Scenario(),{},True,None),
 ('minus18-repaired','regression',TissueConfig(spring_n_per_m=1.9),minus,{'extra_hold_s':2.5},True,None),
 ('corridor-repaired','regression',TissueConfig(**observed['config']),Scenario(**observed['scenario']),{},True,None),
 ('no-grip','control',base,Scenario(),{'no_grip':True},False,'grasp_not_established'),
 ('operator-stop','control',base,Scenario(),{'stop_work_at':.35},False,'scripted_bimanual_operator_stop'),
 ('no-authorization','control',base,Scenario(),{},False,None)]
rng=random.Random(20261211)
for i in range(6):
 s=Scenario(yaw_deg=rng.uniform(-26,26),translate_x_m=rng.uniform(-.0015,.0015),
 translate_y_m=rng.uniform(-.0015,.0015),target_along_m=rng.uniform(-.0025,.0025),
 target_across_m=rng.uniform(-.0006,.0006),protected_side=rng.choice((-1,1)),
 camera_offset_x_m=rng.uniform(-.006,.006),camera_offset_y_m=rng.uniform(-.006,.006))
 cases.append((f'fresh-{i+1:02d}','new',TissueConfig(spring_n_per_m=rng.uniform(1.6,2)),s,{'extra_hold_s':1.2},True,None))
selected=[c for c in cases if args.group=='all' or (c[1]=='new')==(args.group=='new')]
out=ROOT/'results/planned-v1';out.mkdir(exist_ok=True)
sources={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in
 ('planned_coordination.py','coordinated_exposure.py','bimanual_exposure.py','adaptive_exposure.py','synthetic_appendix.py','dvrk_pick_place.py')}
from dataclasses import asdict
manifest=[{'name':n,'group':g,'config':asdict(cfg),'scenario':asdict(s),'parameters':params} for n,g,cfg,s,params,*_ in selected]
(out/f'manifest-{args.group}.json').write_text(json.dumps({'seed':20261211,'sources':sources,'cases':manifest},indent=2),encoding='utf-8')
summary={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'expected_cases':len(selected),
 'completed':False,'all_passed':False,'sources':sources,'cases':{}}
for name,group,cfg,s,params,positive,reason in selected:
 print('PLANNED '+name,flush=True);scene=PlannedCoordination(cfg,scenario=s,**params)
 try:
  r=scene.run(name!='no-authorization')
  passed=r['success']==positive and r['stop_reason']==reason and r['total_tool_attachment_constraints']==0
  if positive:passed &= r['work_complete'] and len(r['work_events'])==2 and r['final_bilateral_grasp']
  elif name=='no-authorization':passed &= r['state']=='WAITING_AUTHORIZATION' and r['working_trajectory_command_steps']==0
  else:passed &= r['state']=='STOPPED' and r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0 and max(r['stop_tip_drift_mm'],r['working_stop_tip_drift_mm'])<.5
  r.update(validation_case=name,validation_group=group,validation_passed=bool(passed),sources=sources)
  (out/(name+'.json')).write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
  summary['cases'][name]={key:r[key] for key in ('success','state','stop_reason','peak_grip_slip_mm',
   'min_tissue_exposure_during_work','min_surrounding_context_visibility','peak_normal_contact_sum_n','wall_seconds')}
  summary['cases'][name].update(passed=bool(passed),group=group,plans=len(r['working_path_plans']),
   corridor_actions=len(r['working_corridor_actions']),report=name+'.json')
 finally:p.disconnect(scene.client)
 summary['completed']=len(summary['cases'])==len(selected)
 summary['all_passed']=summary['completed'] and all(c['passed'] for c in summary['cases'].values())
 (out/f'summary-{args.group}.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 print(name+': '+('PASS' if passed else 'FAIL')+' / '+str(r['stop_reason']),flush=True)
raise SystemExit(0 if summary['all_passed'] else 1)

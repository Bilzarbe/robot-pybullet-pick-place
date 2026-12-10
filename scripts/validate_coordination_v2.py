"""Prolonged two-arm regression, frozen new cases and supervision controls."""
import argparse
from dataclasses import replace,asdict
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import random
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from coordinated_exposure import CoordinatedExposure,Scenario,TissueConfig

parser=argparse.ArgumentParser()
parser.add_argument('--group',choices=('reference','new','all'),default='all')
parser.add_argument('--case')
args=parser.parse_args()
base=TissueConfig()
minus=Scenario(yaw_deg=-18,translate_x_m=-.0015,translate_y_m=-.001,target_along_m=-.0018,
 target_across_m=-.0006,protected_side=1,camera_offset_x_m=.004,camera_offset_y_m=-.004)
cases=[
 ('nominal','regression',base,Scenario(),{},True,None),
 ('mirrored','regression',base,Scenario(protected_side=1),{},True,None),
 ('rotated30','regression',replace(base,spring_n_per_m=1.5),Scenario(yaw_deg=30,translate_x_m=.001,
 translate_y_m=-.001,target_along_m=.002,target_across_m=-.0008,protected_side=1,camera_offset_x_m=.006),{},True,None),
 ('minus18-repaired','regression',replace(base,spring_n_per_m=1.9),minus,{'extra_hold_s':2.5},True,None),
 ('plus18-regression','regression',replace(base,spring_n_per_m=1.7),Scenario(yaw_deg=18,translate_x_m=.0015,
 translate_y_m=.001,target_along_m=.0028,target_across_m=.0006,protected_side=-1,camera_offset_x_m=-.006,
 camera_offset_y_m=.004),{},True,None),
 ('operator-stop','control',base,Scenario(),{'stop_work_at':.35},False,'scripted_bimanual_operator_stop'),
 ('no-grip','control',base,Scenario(),{'no_grip':True},False,'grasp_not_established'),
 ('work-force','control',base,Scenario(),{'work_force_limit':.00001},False,'working_force_limit'),
 ('protected-contact','control',base,Scenario(),{'inject_guard':'protected'},False,'working_arm_protected_region'),
 ('interarm-contact','control',base,Scenario(),{'inject_guard':'interarm'},False,('interarm_contact','interarm_clearance')),
 ('outside-domain','control',base,Scenario(yaw_deg=60),{},False,'outside_synthetic_domain'),
 ('no-authorization','control',base,Scenario(),{},False,None),
]
rng=random.Random(20261210)
for i in range(8):
 scenario=Scenario(yaw_deg=rng.uniform(-34,34),translate_x_m=rng.uniform(-.0025,.0025),
 translate_y_m=rng.uniform(-.0025,.0025),target_along_m=rng.uniform(-.0038,.0038),
 target_across_m=rng.uniform(-.001,.001),protected_side=rng.choice((-1,1)),
 camera_offset_x_m=rng.uniform(-.008,.008),camera_offset_y_m=rng.uniform(-.008,.008))
 cfg=replace(base,spring_n_per_m=rng.uniform(1.5,2.1),mass_kg=rng.uniform(.0009,.0011))
 cases.append((f'new-{i+1:02d}','new',cfg,scenario,{'extra_hold_s':1.2},True,None))
out=ROOT/'results/bimanual-v2';out.mkdir(parents=True,exist_ok=True)
sources={name:hashlib.sha256((ROOT/'src'/name).read_bytes()).hexdigest()
 for name in ('coordinated_exposure.py','bimanual_exposure.py','adaptive_exposure.py','synthetic_appendix.py','dvrk_pick_place.py')}
selected=[c for c in cases if (args.group=='all' or (c[1]=='new')==(args.group=='new'))
          and (not args.case or c[0]==args.case)]
if not selected:parser.error('No case selected')
manifest={'seed':20261210,'sources':sources,'cases':[{'name':n,'group':g,'config':asdict(cfg),
 'scenario':asdict(s),'parameters':params,'expected_success':positive} for n,g,cfg,s,params,positive,_ in selected]}
(out/('manifest-'+(args.case or args.group)+'.json')).write_text(json.dumps(manifest,indent=2),encoding='utf-8')
summary={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'expected_cases':len(selected),
 'completed':False,'all_passed':False,'sources':sources,'cases':{}}
for name,group,cfg,scenario,params,positive,reason in selected:
 print('COORDINATION '+name,flush=True)
 scene=CoordinatedExposure(cfg,scenario=scenario,**params)
 try:
  r=scene.run(name!='no-authorization')
  reasons=reason if isinstance(reason,tuple) else (reason,)
  passed=r['success']==positive and r['stop_reason'] in reasons and r['total_tool_attachment_constraints']==0
  if positive:
   passed &= r['work_complete'] and len(r['work_events'])==2 and r['final_bilateral_grasp']
   passed &= r['min_tissue_exposure_during_work']>=cfg.visibility_goal and r['min_surrounding_context_visibility']>=.4
   passed &= r['peak_normal_contact_sum_n']<=cfg.normal_force_limit_n and r['peak_working_normal_force_n']<=r['work_force_limit_n']
  elif name=='no-authorization':
   passed &= r['state']=='WAITING_AUTHORIZATION' and r['trajectory_command_steps']==r['working_trajectory_command_steps']==0
  else:
   passed &= r['state']=='STOPPED' and r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
   passed &= r['max_stopped_grip_torque_delta']==0
   passed &= max(r['stop_tip_drift_mm'],r['working_stop_tip_drift_mm'])<.5
  r.update(validation_case=name,validation_group=group,validation_passed=bool(passed),sources=sources)
  (out/(name+'.json')).write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
  summary['cases'][name]={key:r[key] for key in ('success','state','stop_reason','peak_grip_slip_mm',
   'peak_normal_contact_sum_n','peak_grip_torque_nm','peak_working_normal_force_n',
   'min_tissue_exposure_during_work','min_surrounding_context_visibility','wall_seconds')}
  summary['cases'][name].update(passed=bool(passed),group=group,report=name+'.json')
 finally:p.disconnect(scene.client)
 summary['completed']=len(summary['cases'])==len(selected)
 summary['all_passed']=summary['completed'] and all(c['passed'] for c in summary['cases'].values())
 (out/('summary-'+(args.case or args.group)+'.json')).write_text(json.dumps(summary,indent=2),encoding='utf-8')
 print(name+': '+('PASS' if passed else 'FAIL')+' / '+str(r['stop_reason']),flush=True)
raise SystemExit(0 if summary['all_passed'] else 1)

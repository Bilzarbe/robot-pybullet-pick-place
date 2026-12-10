"""Frozen bimanual scenarios, native-contact guards and two-arm stop checks."""
import argparse
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from bimanual_exposure import BimanualExposure,Scenario,TissueConfig

parser = argparse.ArgumentParser()
parser.add_argument('--group',choices=['regression','heldout','controls','all'],default='all')
parser.add_argument('--case')
args = parser.parse_args()
base = TissueConfig()
cases = [
 ('nominal','regression',base,Scenario(),{},True,None),
 ('mirrored','regression',base,Scenario(protected_side=1),{},True,None),
 ('rotated','regression',replace(base,spring_n_per_m=1.5),
  Scenario(yaw_deg=30,translate_x_m=.001,translate_y_m=-.001,target_along_m=.002,
           target_across_m=-.0008,protected_side=1,camera_offset_x_m=.006),{},True,None),
 ('new-positive','heldout',replace(base,spring_n_per_m=1.7),
  Scenario(yaw_deg=18,translate_x_m=.0015,translate_y_m=.001,target_along_m=.0028,
           target_across_m=.0006,protected_side=-1,camera_offset_x_m=-.006,camera_offset_y_m=.004),{},True,None),
 ('new-negative','heldout',replace(base,spring_n_per_m=1.9),
  Scenario(yaw_deg=-18,translate_x_m=-.0015,translate_y_m=-.001,target_along_m=-.0018,
           target_across_m=-.0006,protected_side=1,camera_offset_x_m=.004,camera_offset_y_m=-.004),{},True,None),
 ('operator-stop','controls',base,Scenario(),{'stop_work_at':.35},False,'scripted_bimanual_operator_stop'),
 ('no-grip','controls',base,Scenario(),{'no_grip':True},False,'grasp_not_established'),
 ('work-force','controls',base,Scenario(),{'work_force_limit':.00001},False,'working_force_limit'),
 ('protected-contact','controls',base,Scenario(),{'inject_guard':'protected'},False,'working_arm_protected_region'),
 ('interarm-contact','controls',base,Scenario(),{'inject_guard':'interarm'},False,('interarm_contact','interarm_clearance')),
 ('outside-domain','controls',base,Scenario(yaw_deg=60),{},False,'outside_synthetic_domain'),
 ('no-authorization','controls',base,Scenario(),{},False,None),
]
out = ROOT/'results/bimanual'; out.mkdir(parents=True,exist_ok=True)
selected = [c for c in cases if (args.group == 'all' or c[1] == args.group) and (not args.case or c[0] == args.case)]
if not selected: parser.error('No matching case')
summary = {'measured_at_utc':datetime.now(timezone.utc).isoformat(),'group':args.group,
 'expected_cases':len(selected),'completed':False,'all_passed':False,'cases':{},
 'source_sha256':hashlib.sha256((ROOT/'src/bimanual_exposure.py').read_bytes()).hexdigest(),
 'scope':'Two classic PSMs; separate compliant work patch, not an appendectomy or anatomical mesoappendix.'}
for name,group,cfg,scenario,parameters,expect_success,reason in selected:
 print('BIMANUAL CASE '+name,flush=True)
 scene = BimanualExposure(cfg,scenario=scenario,**parameters)
 try:
  report = scene.run(name != 'no-authorization')
  expected_reasons = reason if isinstance(reason,tuple) else (reason,)
  passed = report['success'] == expect_success and report['stop_reason'] in expected_reasons
  passed &= report['total_tool_attachment_constraints'] == 0
  if expect_success:
   passed &= report['work_complete'] and len(report['work_events']) == 2
   passed &= report['min_tissue_exposure_during_work'] >= cfg.visibility_goal
   passed &= report['peak_working_normal_force_n'] <= report['work_force_limit_n']
   passed &= report['peak_rcm_drift_mm'] < 1
   passed &= report['min_surrounding_context_visibility'] >= .4
  elif name == 'no-authorization':
   passed &= report['state'] == 'WAITING_AUTHORIZATION' and report['trajectory_command_steps'] == 0
   passed &= report['working_trajectory_command_steps'] == 0
  else:
   passed &= report['state'] == 'STOPPED' and report['max_stopped_command_delta'] == 0
   passed &= report['working_max_stopped_command_delta'] == 0
   passed &= report['stop_tip_drift_mm'] < .5 and report['working_stop_tip_drift_mm'] < .5
  if name in ('no-grip','outside-domain'): passed &= report['working_trajectory_command_steps'] == 0
  report.update(validation_case=name,validation_group=group,validation_passed=bool(passed))
  (out/(name+'.json')).write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
  summary['cases'][name] = {key:report[key] for key in ('success','state','stop_reason','work_complete',
    'peak_working_normal_force_n','peak_patch_displacement_mm','peak_rcm_drift_mm',
    'min_tissue_exposure_during_work','min_raw_visibility_during_work','min_surrounding_context_visibility','working_stop_tip_drift_mm','wall_seconds')}
  summary['cases'][name].update(passed=bool(passed),group=group,report=name+'.json')
 finally: p.disconnect(scene.client)
 summary['completed'] = len(summary['cases']) == len(selected)
 summary['all_passed'] = summary['completed'] and all(c['passed'] for c in summary['cases'].values())
 label = args.case or args.group
 (out/('summary-'+label+'.json')).write_text(json.dumps(summary,indent=2),encoding='utf-8')
 print(name+': '+('PASS' if passed else 'FAIL')+' / '+str(report['stop_reason']),flush=True)
raise SystemExit(0 if summary['all_passed'] else 1)

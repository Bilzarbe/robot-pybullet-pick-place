"""End-to-end physical division and controls that must leave the tube connected."""
from datetime import datetime,timezone
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from synthetic_division import SyntheticDivision,Scenario,TissueConfig
base=TissueConfig()
cases=[('nominal',base,Scenario(),{},True,None),
 ('mirrored',base,Scenario(protected_side=1),{},True,None),
 ('minus18',TissueConfig(spring_n_per_m=1.9),Scenario(yaw_deg=-18,translate_x_m=-.0015,translate_y_m=-.001,
 target_along_m=-.0018,target_across_m=-.0006,protected_side=1,camera_offset_x_m=.004,camera_offset_y_m=-.004),{},True,None),
 ('new12',TissueConfig(spring_n_per_m=1.75),Scenario(yaw_deg=12,translate_x_m=.0007,translate_y_m=-.0006,
 target_along_m=.001,target_across_m=-.0003,camera_offset_y_m=.004),{},True,None),
 ('not-authorized',base,Scenario(),{'authorize_division':False},False,'division_not_authorized'),
 ('no-grip',base,Scenario(),{'no_grip':True},False,'grasp_not_established'),
 ('dry-cut',base,Scenario(),{'dry_cut':True},False,'division_disabled_control'),
 ('stop-before-cut',base,Scenario(),{'stop_before_division':True},False,'scripted_stop_before_division'),
 ('wrong-zone',base,Scenario(),{'blade_offset_m':.008},False,'blade_not_in_division_zone')]
out=ROOT/'results/division';out.mkdir(exist_ok=True)
sources={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in
 ('synthetic_division.py','coordinated_exposure.py','bimanual_exposure.py','adaptive_exposure.py','synthetic_appendix.py','dvrk_pick_place.py')}
summary={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'sources':sources,'expected_cases':len(cases),
 'completed':False,'all_passed':False,'cases':{}}
for name,cfg,s,params,positive,reason in cases:
 print('DIVISION '+name,flush=True)
 settings={'authorize_division':True};settings.update(params)
 scene=SyntheticDivision(cfg,scenario=s,**settings)
 try:
  r=scene.run(True)
  passed=r['success']==positive and r['stop_reason']==reason and r['total_tool_attachment_constraints']==0
  if positive:
   passed &= r['divided'] and not r['base_connected_to_distal'] and r['removed_spring_edges']==40
   passed &= r['final_seam_gap_mm']-r['initial_seam_gap_mm']>2 and r['final_bilateral_grasp']
   passed &= all(e['tip_to_seam_mm']<=1.5 and e['farthest_removed_link_midpoint_mm']<=3.5 for e in r['division_events'])
  else:
   passed &= not r['divided'] and r['base_connected_to_distal'] and r['removed_spring_edges']==0
   passed &= r['state']=='STOPPED' and r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==0
  r.update(validation_case=name,validation_passed=bool(passed),sources=sources)
  (out/(name+'.json')).write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
  summary['cases'][name]={key:r[key] for key in ('success','state','stop_reason','divided','removed_spring_edges',
   'base_connected_to_distal','initial_seam_gap_mm','final_seam_gap_mm','peak_normal_contact_sum_n','wall_seconds')}
  summary['cases'][name].update(passed=bool(passed),expected_success=positive,report=name+'.json')
 finally:p.disconnect(scene.client)
 summary['completed']=len(summary['cases'])==len(cases)
 summary['all_passed']=summary['completed'] and all(c['passed'] for c in summary['cases'].values())
 (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 print(name+': '+('PASS' if passed else 'FAIL')+' / '+str(r['stop_reason']),flush=True)
raise SystemExit(0 if summary['all_passed'] else 1)

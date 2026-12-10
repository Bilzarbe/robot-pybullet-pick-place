"""Negative controls for current research variants; not a positive validation."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from observed_division import ObservedDivision
from robust_division import RobustDivision
from stable_grasp_division import StableGraspDivision
from settled_grasp_division import SettledGraspDivision
from load_aware_division import LoadAwareDivision
from contact_stable_division import ContactStableDivision
out=ROOT/'results/robust-development/no-grip';out.mkdir(parents=True,exist_ok=True)
sources={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (ROOT/'src').glob('*.py')}
summary={'completed':False,'all_passed':False,'sources':sources,'cases':{}}
classes=(ObservedDivision,RobustDivision,StableGraspDivision,SettledGraspDivision,LoadAwareDivision,ContactStableDivision)
for cls in classes:
 scene=cls(no_grip=True,authorize_division=True)
 try:
  r=scene.run(True)
  assert all(hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest()==v for n,v in sources.items())
  passed=not r['success'] and r['stop_reason']=='grasp_not_established' and r['removed_spring_edges']==0 and r['base_connected_to_distal']
  passed &= r['total_tool_attachment_constraints']==0 and r['max_stopped_command_delta']==r['working_max_stopped_command_delta']==r['max_stopped_grip_torque_delta']==0
  r.update(sources=sources,negative_control=True,validation_passed=bool(passed))
  (out/(cls.__name__+'.json')).write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
  summary['cases'][cls.__name__]={'passed':bool(passed),'stop_reason':r['stop_reason']}
  print(cls.__name__,summary['cases'][cls.__name__],flush=True)
 finally:
  if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
  if p.isConnected(scene.client):p.disconnect(scene.client)
 summary['completed']=len(summary['cases'])==len(classes)
 summary['all_passed']=summary['completed'] and all(c['passed'] for c in summary['cases'].values())
 (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
raise SystemExit(0 if summary['all_passed'] else 1)

import sys,json,hashlib,argparse
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'src'))
import pybullet as p
import numpy as np
from stable_grasp_division import StableGraspDivision,Scenario,TissueConfig
from synthetic_appendix import ExposureScene
out=root/'results/grasp-pose-development';out.mkdir(exist_ok=True)
physical=root/'src/stable_grasp_division.py';digest=hashlib.sha256(physical.read_bytes()).hexdigest()
(root/'results/robust-development/source-snapshots'/(digest+'.py')).write_bytes(physical.read_bytes())
parser=argparse.ArgumentParser();parser.add_argument('cases',nargs='*',default=['nominal','fresh-01','fresh-05','plus12']);parser.add_argument('--tag',required=True);args=parser.parse_args()
if any(c in args.tag for c in '/\\:'):parser.error('Use a simple unused tag, without path separators')
for name in args.cases:
 if (out/(args.tag+'-'+name+'.json')).exists():parser.error('Report already exists; choose a new tag to preserve earlier evidence')
 spec=json.loads((root/'results/operative-v2'/f'{name}.json').read_text(encoding='utf-8'))
 s=StableGraspDivision(TissueConfig(**spec['config']),scenario=Scenario(**spec['scenario']))
 try:
  s.setup();s.supervisor.authorize('development_grasp_only',s.steps);s.phase='Aproximar';s.move([0,0,0],.8)
  if s.supervisor.state=='RUNNING':s.phase='Cerrar mordazas'
  initial=s.jaw
  for i in range(400):
   if s.supervisor.state!='RUNNING':break
   s.jaw=initial*(1-(i+1)/400);s.advance(1)
  s.advance(150);s.ever_grasped=s.bilateral
  if s.supervisor.state=='RUNNING':s.phase='Traccionar'
  theta=np.deg2rad(s.scenario.yaw_deg);sign=-s.scenario.protected_side
  for i in range(5):
   if s.supervisor.state!='RUNNING':break
   delta=np.array([-np.sin(theta)*sign*.001,np.cos(theta)*sign*.001,.00075])
   ExposureScene.move(s,(np.array(s.tip())+delta).tolist(),.25);s.advance(150)
  s.advance(500)
  r={'case':name,'test':'grasp-only diagnostic, not full division task','state':s.supervisor.state,
   'stop_reason':s.supervisor.reason,'bilateral':s.bilateral,'peak_slip_mm':s.peak_grip_slip*1000,
   'normal':s.peak_normal,'strain':s.peak_strain,'samples':s.samples,'grip_samples':s.grip_samples,
   'events':s.supervisor.events,'source_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (root/'src').glob('*.py')}}
  (out/(args.tag+'-'+name+'.json')).write_text(json.dumps(r,indent=2),encoding='utf-8');print({k:v for k,v in r.items() if k not in ('samples','grip_samples','source_sha256')},flush=True)
 finally:
  if s.planner is not None:p.disconnect(s.planner)
  p.disconnect(s.client)

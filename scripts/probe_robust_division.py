"""Development probes: observed cases only, never called independent validation."""
import argparse,json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from robust_division import RobustDivision,Scenario,TissueConfig
from stable_grasp_division import StableGraspDivision
from observed_division import ObservedDivision
from settled_grasp_division import SettledGraspDivision
from load_aware_division import LoadAwareDivision
from contact_stable_division import ContactStableDivision
parser=argparse.ArgumentParser();parser.add_argument('cases',nargs='+');parser.add_argument('--tag',required=True);parser.add_argument('--stable',action='store_true');parser.add_argument('--camera-only',action='store_true');parser.add_argument('--settled',action='store_true');parser.add_argument('--load-aware',action='store_true');parser.add_argument('--contact-stable',action='store_true');parser.add_argument('--debug-contacts',action='store_true');parser.add_argument('--radius',type=float);args=parser.parse_args()
if any(c in args.tag for c in '/\\:'):parser.error('Use a simple unused tag, without path separators')
out=ROOT/'results/robust-development';out.mkdir(exist_ok=True)
sources={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (ROOT/'src').glob('*.py')}
archive=out/'source-snapshots';archive.mkdir(exist_ok=True)
physical=ROOT/'src/robust_division.py'
(archive/(sources[physical.name]+'.py')).write_bytes(physical.read_bytes())
stable=ROOT/'src/stable_grasp_division.py'
(archive/(sources[stable.name]+'.py')).write_bytes(stable.read_bytes())
for name in ('observed_division.py','settled_grasp_division.py','load_aware_division.py','contact_stable_division.py'):
 f=ROOT/'src'/name;(archive/(sources[name]+'.py')).write_bytes(f.read_bytes())
for name in args.cases:
 if (out/f'{args.tag}-{name}.json').exists():parser.error('Report already exists; choose a new tag to preserve earlier evidence')
 spec=json.loads((ROOT/'results/operative-v2'/f'{name}.json').read_text(encoding='utf-8'))
 settings={} if args.radius is None else {'angular_contact_radius_m':args.radius}
 cls=ContactStableDivision if args.contact_stable else LoadAwareDivision if args.load_aware else SettledGraspDivision if args.settled else ObservedDivision if args.camera_only else StableGraspDivision if args.stable else RobustDivision
 if args.debug_contacts:
  class ContactDiagnostic(cls):
   def __init__(self,*a,**kw):self.contact_alerts=[];super().__init__(*a,**kw)
   def read_metrics(self):
    contacts=super().read_metrics()
    if (self.normal>.5 or self.force>.2) and len(self.contact_alerts)<30:
     self.contact_alerts.append({'step':self.steps,'phase':self.phase,'state':self.supervisor.state,
      'normal':self.normal,'force':self.force,'contacts':[{'link':c[3],'body':'core' if c[2]==self.grip_core else 'particle',
       'normal_n':c[9],'position_m':list(c[5])} for c in contacts if c[9]>0]})
    return contacts
  cls=ContactDiagnostic
 scene=cls(TissueConfig(**spec['config']),scenario=Scenario(**spec['scenario']),authorize_division=True,**settings,
                      extra_hold_s=spec.get('extra_hold_s',.8))
 try:
  r=scene.run(True)
  if args.debug_contacts:r['contact_alerts']=scene.contact_alerts
  assert hashlib.sha256(physical.read_bytes()).hexdigest()==sources[physical.name], 'Physical source changed during probe'
  if args.stable:assert hashlib.sha256(stable.read_bytes()).hexdigest()==sources[stable.name]
  r['sources']=sources
  (out/f'{args.tag}-{name}.json').write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
  print(name,{k:r.get(k) for k in ('success','stop_reason','peak_axial_tensile_strain','removed_spring_edges','minimum_cut_site_exposure','exposure_action_count')},flush=True)
 finally:
  if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
  if p.isConnected(scene.client):p.disconnect(scene.client)

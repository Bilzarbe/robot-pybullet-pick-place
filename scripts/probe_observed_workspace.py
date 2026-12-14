import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from observed_grasp_workspace import ObservedGraspWorkspace
from contact_stable_division import Scenario,TissueConfig
parser=argparse.ArgumentParser();parser.add_argument('case',choices=('old04','nominal','minus18','nogrip','stop'))
args=parser.parse_args();cfg=TissueConfig();scenario=Scenario()
if args.case=='old04':
    old=json.loads((ROOT/'results/workspace-development/independent-04.json').read_text(encoding='utf-8'))
    cfg=TissueConfig(**old['config']);scenario=Scenario(**old['scenario'])
elif args.case=='minus18':scenario=Scenario(yaw_deg=-18)
out=ROOT/'results/observed-workspace-development'/f'clearance-{args.case}.json';out.parent.mkdir(exist_ok=True)
if out.exists():raise SystemExit('Preserve existing report')
sources={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in ('observed_grasp_workspace.py','access_refinement.py','workspace_exposure.py','workspace_mechanics.py','gentle_exposure.py','port_exposure.py','access_ports.py','connected_anatomy.py')}
scene=ObservedGraspWorkspace(cfg,scenario=scenario,no_grip=args.case=='nogrip',stop_at=2 if args.case=='stop' else None)
try:
    r=scene.run(True)
    assert all(hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest()==digest for n,digest in sources.items())
    r['frozen_sources']=sources;out.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
    print(args.case,{k:r[k] for k in ('exposure_success','stop_reason','peak_axial_tensile_strain')})
finally:
    if p.isConnected(scene.client):p.disconnect(scene.client)

import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from shaft_workspace import ShaftWorkspace
from contact_stable_division import TissueConfig,Scenario
parser=argparse.ArgumentParser();parser.add_argument('case',choices=('new-03','new-05','new-06','nominal','nogrip','minus18','stop'))
args=parser.parse_args();cfg=TissueConfig();scenario=Scenario()
if args.case.startswith('new-'):
    old=json.loads((ROOT/'results/workspace-v2'/(args.case+'.json')).read_text(encoding='utf-8'))
    cfg=TissueConfig(**old['config']);scenario=Scenario(**old['scenario'])
elif args.case=='minus18':scenario=Scenario(yaw_deg=-18)
out=ROOT/'results/shaft-development'/('hover-'+args.case+'.json');out.parent.mkdir(exist_ok=True)
if out.exists():raise SystemExit('Preserve existing report')
names=('src/shaft_workspace.py','src/observed_grasp_workspace.py','src/access_refinement.py','assets/psm_shaft/psm.urdf')
sources={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names}
scene=ShaftWorkspace(cfg,scenario=scenario,no_grip=args.case=='nogrip',stop_at=2 if args.case=='stop' else None)
try:
    r=scene.run(True)
    assert all(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==digest for n,digest in sources.items())
    r['frozen_sources']=sources;out.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
    print(args.case,{k:r[k] for k in ('exposure_success','stop_reason','peak_axial_tensile_strain','peak_valve_normal_n')})
finally:
    if p.isConnected(scene.client):p.disconnect(scene.client)

import argparse,hashlib,json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from workspace_exposure import WorkspaceExposure
from contact_stable_division import Scenario
parser=argparse.ArgumentParser();parser.add_argument('--yaw',type=float,default=0)
parser.add_argument('--no-grip',action='store_true');parser.add_argument('--stop-at',type=float)
parser.add_argument('--new-case',type=int,choices=range(4));args=parser.parse_args()
scenario=Scenario(yaw_deg=args.yaw)
if args.new_case is not None:
    rng=random.Random(740913)
    scenarios=[Scenario(yaw_deg=rng.uniform(-24,24),translate_x_m=rng.uniform(-.0007,.0007),
        translate_y_m=rng.uniform(-.0007,.0007),target_along_m=rng.uniform(-.001,.001),
        target_across_m=rng.uniform(-.0003,.0003)) for _ in range(4)]
    scenario=scenarios[args.new_case]
sources={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in ('workspace_exposure.py','workspace_mechanics.py','gentle_exposure.py','port_exposure.py','access_ports.py','connected_anatomy.py')}
out=ROOT/'results/workspace-development'/f'frozen-yaw-{args.yaw}-nogrip-{args.no_grip}-stop-{args.stop_at}.json'
if args.new_case is not None:out=out.with_name(f'independent-{args.new_case+1:02d}.json')
out.parent.mkdir(exist_ok=True)
if out.exists():raise SystemExit('Preserve existing report')
scene=WorkspaceExposure(scenario=scenario,no_grip=args.no_grip,stop_at=args.stop_at)
try:
    r=scene.run(True)
    assert all(hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest()==digest for n,digest in sources.items()),'Source changed during trial'
    r['frozen_sources']=sources
    out.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
    print({k:r[k] for k in ('exposure_success','stop_reason','peak_wall_normal_n','peak_valve_normal_n','scope_max_stopped_command_delta')})
finally:
    if p.isConnected(scene.client):p.disconnect(scene.client)

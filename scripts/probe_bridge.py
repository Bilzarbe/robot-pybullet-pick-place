"""Development probes preserve the original v3 reports and conditions."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from bridge_division import BridgeDivision
from supervised_bridge import SupervisedBridge
from contact_stable_division import Scenario,TissueConfig
parser=argparse.ArgumentParser();parser.add_argument('case');parser.add_argument('--clearance',type=float,default=.001)
parser.add_argument('--no-grip',action='store_true');parser.add_argument('--supervised',action='store_true')
parser.add_argument('--action',choices=('authorize','withhold','stop'),default='authorize');args=parser.parse_args()
old=json.loads((ROOT/'results/operative-v3'/f'{args.case}.json').read_text(encoding='utf-8'))
out=ROOT/'results/bridge-development'/f'gate-reserve-{args.case}-{args.clearance}-{args.no_grip}-{args.supervised}-{args.action}.json'
out.parent.mkdir(exist_ok=True)
if out.exists():raise SystemExit('Refusing to overwrite development evidence')
cls=SupervisedBridge if args.supervised else BridgeDivision
settings={'recovery_action':args.action} if args.supervised else {}
scene=cls(TissueConfig(**old['config']),scenario=Scenario(**old['scenario']),
    authorize_division=True,bridge_clearance_m=args.clearance,no_grip=args.no_grip,**settings)
try:
    r=scene.run(True)
    out.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
    print({k:r[k] for k in ('success','stop_reason','removed_spring_edges','wall_seconds','stop_contacts')})
finally:
    if p.isConnected(scene.client):p.disconnect(scene.client)

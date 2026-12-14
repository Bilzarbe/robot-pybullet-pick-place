import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from port_exposure import PortExposure
from contact_stable_division import Scenario
parser=argparse.ArgumentParser();parser.add_argument('--yaw',type=float,default=0)
parser.add_argument('--no-grip',action='store_true');parser.add_argument('--offset',type=float,default=0)
parser.add_argument('--stop-at',type=float)
args=parser.parse_args();out=ROOT/'results/access-development'/f'entry-ray-yaw-{args.yaw}-nogrip-{args.no_grip}-offset-{args.offset}-stop-{args.stop_at}.json'
out.parent.mkdir(exist_ok=True)
if out.exists():raise SystemExit('Preserve existing report')
scene=PortExposure(scenario=Scenario(yaw_deg=args.yaw),no_grip=args.no_grip,port_offset_m=args.offset,stop_at=args.stop_at)
try:
    r=scene.run(True);out.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
    print({k:r[k] for k in ('exposure_success','state','stop_reason','minimum_port_clearance_mm','peak_access_port_normal_n')})
finally:
    if p.isConnected(scene.client):p.disconnect(scene.client)

"""Run the candidate synthetic benchmark without a native window."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from contact_stable_division import ContactStableDivision,Scenario
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--auto-authorize',action='store_true');parser.add_argument('--authorize-division',action='store_true')
parser.add_argument('--no-grip',action='store_true');parser.add_argument('--yaw',type=float,default=0)
parser.add_argument('--output',type=Path,default=ROOT/'results/operative-v3/manual.json');args=parser.parse_args()
scene=ContactStableDivision(scenario=Scenario(yaw_deg=args.yaw),authorize_division=args.authorize_division,no_grip=args.no_grip)
try:
 r=scene.run(args.auto_authorize)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 args.output.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
 print({k:r.get(k) for k in ('success','state','stop_reason','removed_spring_edges')},flush=True)
finally:
 if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
 if p.isConnected(scene.client):p.disconnect(scene.client)
raise SystemExit(0 if r['success'] else 1)

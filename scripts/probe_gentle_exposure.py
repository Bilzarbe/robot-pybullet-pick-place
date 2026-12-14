import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import pybullet as p
from gentle_exposure import GentleExposure
from contact_stable_division import Scenario
parser=argparse.ArgumentParser();parser.add_argument('--yaw',type=float,default=0)
parser.add_argument('--no-grip',action='store_true');args=parser.parse_args()
out=ROOT/'results/gentle-development'/f'frame-yaw-{args.yaw}-nogrip-{args.no_grip}.json'
out.parent.mkdir(exist_ok=True)
if out.exists():raise SystemExit('Preserve existing report')
scene=GentleExposure(scenario=Scenario(yaw_deg=args.yaw),no_grip=args.no_grip)
try:
    r=scene.run(True);out.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
    print({k:r[k] for k in ('exposure_success','stop_reason','peak_axial_tensile_strain','final_bilateral_grasp')})
finally:
    if p.isConnected(scene.client):p.disconnect(scene.client)

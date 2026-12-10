"""Native operator controls for the short-action synthetic research scene."""
import argparse,hashlib,json
from pathlib import Path
import pybullet as p
from operative_ui import OperativeUI
from contact_stable_division import ContactStableDivision,Scenario,ROOT


class RobustUI(OperativeUI,ContactStableDivision):
    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r['robust_interface_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        return r


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--auto-authorize',action='store_true')
    parser.add_argument('--authorize-division',action='store_true')
    parser.add_argument('--yaw',type=float,default=0)
    parser.add_argument('--protected-side',type=int,choices=(-1,1),default=-1)
    parser.add_argument('--output',type=Path,default=ROOT/'results/operative-v3/manual-gui.json')
    args=parser.parse_args()
    scene=RobustUI(authorize_division=args.authorize_division,scenario=Scenario(yaw_deg=args.yaw,protected_side=args.protected_side))
    try:
        try:r=scene.run(args.auto_authorize)
        except p.error:
            if p.isConnected(scene.client):raise
            r={'success':False,'state':'GUI_CLOSED','stop_reason':'window_closed','operator_key_events':scene.operator_keys}
        args.output.parent.mkdir(exist_ok=True,parents=True)
        args.output.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
        print({k:r.get(k) for k in ('success','state','stop_reason','removed_spring_edges')},flush=True)
    finally:
        if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
        if p.isConnected(scene.client):p.disconnect(scene.client)
    return 0 if r.get('success') or r.get('stop_reason') in ('operator_stop','window_closed') else 1

if __name__=='__main__':raise SystemExit(main())

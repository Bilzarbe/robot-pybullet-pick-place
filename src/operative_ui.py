"""Operator interface for integrated access and section-tracking division."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
import pybullet as p
from interactive_division import OperatorDivision
from tracking_division import TrackingDivision,Scenario,ROOT


class OperativeUI(OperatorDivision,TrackingDivision):
    def set_operative_camera(self):
        target=np.array(self.camera_target());delta=np.array(self.eye)-target
        pitch=-math.degrees(math.atan2(delta[2],np.linalg.norm(delta[:2])))
        p.resetDebugVisualizerCamera(float(np.linalg.norm(delta)),
            math.degrees(math.atan2(delta[0],-delta[1])),max(-89.5,min(-1.,pitch)),target.tolist())

    def update_visual(self):
        super().update_visual()
        if self.gui and self.camera_mode=='operative':self.set_operative_camera()

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        report['operative_interface_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--auto-authorize',action='store_true')
    parser.add_argument('--authorize-division',action='store_true')
    parser.add_argument('--yaw',type=float,default=0)
    parser.add_argument('--protected-side',type=int,choices=(-1,1),default=-1)
    parser.add_argument('--output',type=Path,default=ROOT/'results/tracking-v2/manual-gui.json')
    args=parser.parse_args()
    scene=OperativeUI(authorize_division=args.authorize_division,
        scenario=Scenario(yaw_deg=args.yaw,protected_side=args.protected_side))
    try:
        try:report=scene.run(args.auto_authorize)
        except p.error:
            if p.isConnected(scene.client):raise
            report={'success':False,'state':'GUI_CLOSED','stop_reason':'window_closed','operator_key_events':scene.operator_keys}
        args.output.parent.mkdir(exist_ok=True,parents=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
        print({k:report.get(k) for k in ('success','state','stop_reason','divided','removed_spring_edges',
            'max_stopped_command_delta','working_max_stopped_command_delta')},flush=True)
    finally:
        if p.isConnected(scene.client):p.disconnect(scene.client)
    return 0 if report.get('success') or report.get('stop_reason') in ('operator_stop','window_closed') else 1

if __name__=='__main__':raise SystemExit(main())

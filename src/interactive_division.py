"""Supported native operator interface for the synthetic division scene."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
import pybullet as p
from synthetic_division import SyntheticDivision,Scenario,ROOT


class OperatorDivision(SyntheticDivision):
    def __init__(self,*args,**kwargs):
        self.operator_keys=[]
        super().__init__(*args,gui=True,**kwargs)

    def setup(self):
        super().setup()
        # ResetSimulation can restore viewer options. Apply after setup too.
        p.configureDebugVisualizer(p.COV_ENABLE_KEYBOARD_SHORTCUTS,0)
        self.set_operative_camera()

    def advance(self,count,monitor=True):
        super().advance(count,monitor)
        # A finite settling interval may finish while paused. Do not let its
        # caller interpret PAUSED as task termination and close the window.
        while self.supervisor.state=='PAUSED':super().advance(1,monitor)

    def set_operative_camera(self):
        target=np.array(self.roi_center)+[0,0,.004];delta=np.array(self.eye)-target
        pitch=-math.degrees(math.atan2(delta[2],np.linalg.norm(delta[:2])))
        # The native viewer becomes singular at an exact vertical pitch.
        p.resetDebugVisualizerCamera(float(np.linalg.norm(delta)),
            math.degrees(math.atan2(delta[0],-delta[1])),max(-89.5,min(-1.,pitch)),target.tolist())

    def live_status(self):
        path=ROOT/'.cache/division-ui-live.json';path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({'step':self.steps,'phase':self.phase,'state':self.supervisor.state,
            'division_authorized':self.division_authorized,'divided':self.divided,
            'keys':self.operator_keys[-12:]}),encoding='utf-8')

    def poll_operator(self):
        for key,flags in p.getKeyboardEvents().items():
            if not flags&(p.KEY_WAS_TRIGGERED|p.KEY_WAS_RELEASED):continue
            previous=self.supervisor.state
            if key in (ord('a'),ord('A')):self.supervisor.authorize('operator_keyboard',self.steps)
            if key in (ord('p'),ord('P')):self.supervisor.pause(self.steps)
            if key in (ord('r'),ord('R')):self.supervisor.resume(self.steps)
            if key in (ord('s'),ord('S'),27):self.stop('operator_stop')
            if key in (ord('k'),ord('K')) and self.supervisor.state=='RUNNING':self.division_authorized=True
            if key in (ord('c'),ord('C')):self.camera_mode='operative';self.set_operative_camera()
            if key in (ord('o'),ord('O')):
                self.camera_mode='overview';p.resetDebugVisualizerCamera(.17,35,-48,[0,0,.009])
            self.operator_keys.append({'step':self.steps,'key':key,'flags':flags,'state_before':previous,
                'state_after':self.supervisor.state,'division_authorized':self.division_authorized})
            self.live_status()
        if self.steps%250==0:self.live_status()

    def run(self,auto_authorize=False):
        report=super().run(auto_authorize)
        report.update(operator_key_events=self.operator_keys,
            operator_interface_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            interface_note='Keyboard shortcuts disabled after setup; accept triggered or released events, idempotent controls; native camera avoids vertical singularity.')
        return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--auto-authorize',action='store_true')
    parser.add_argument('--authorize-division',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT/'results/division/manual-gui.json')
    args=parser.parse_args()
    scene=OperatorDivision(authorize_division=args.authorize_division)
    try:
        try:report=scene.run(args.auto_authorize)
        except p.error:
            if p.isConnected(scene.client):raise
            report={'success':False,'state':'GUI_CLOSED','stop_reason':'window_closed','operator_key_events':scene.operator_keys}
        args.output.parent.mkdir(exist_ok=True,parents=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
        print(json.dumps({k:report.get(k) for k in ('success','state','stop_reason','division_authorized','divided',
             'removed_spring_edges','max_stopped_command_delta','working_max_stopped_command_delta')},indent=2),flush=True)
    finally:
        if p.isConnected(scene.client):p.disconnect(scene.client)
    return 0 if report.get('success') or report.get('stop_reason') in ('operator_stop','window_closed') else 1

if __name__=='__main__':raise SystemExit(main())

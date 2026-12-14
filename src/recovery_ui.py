"""Native review interface for the isolated synthetic division benchmark."""
import argparse,json,hashlib
from pathlib import Path
import pybullet as p
from supervised_bridge import SupervisedBridge
from operative_ui import OperativeUI
from contact_stable_division import Scenario,TissueConfig,ROOT


class RecoveryUI(OperativeUI,SupervisedBridge):
    def poll_operator(self):
        for key,flags in p.getKeyboardEvents().items():
            if not flags&(p.KEY_WAS_TRIGGERED|p.KEY_WAS_RELEASED):continue
            previous=self.supervisor.state
            if key in (ord('a'),ord('A')):self.supervisor.authorize('operator_keyboard',self.steps)
            if key in (ord('p'),ord('P')):self.supervisor.pause(self.steps)
            if key in (ord('r'),ord('R')):self.supervisor.resume(self.steps)
            if key in (ord('s'),ord('S'),27):self.stop('operator_stop')
            if key in (ord('u'),ord('U')):self.authorize_recovery('operator_keyboard_U')
            if key in (ord('k'),ord('K')) and self.supervisor.state=='RUNNING':self.division_authorized=True
            if key in (ord('c'),ord('C')):self.camera_mode='operative';self.set_operative_camera()
            if key in (ord('o'),ord('O')):
                self.camera_mode='overview';p.resetDebugVisualizerCamera(.17,35,-48,[0,0,.009])
            self.operator_keys.append({'step':self.steps,'key':key,'flags':flags,'state_before':previous,
                'state_after':self.supervisor.state,'division_authorized':self.division_authorized})
            self.live_status()
        if self.steps%250==0:self.live_status()

    def run(self,auto_authorize=False):
        r=super().run(auto_authorize)
        r['recovery_interface_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        return r


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',help='Use saved v3 geometry, e.g. unseen-05')
    parser.add_argument('--auto-authorize',action='store_true')
    parser.add_argument('--authorize-division',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT/'results/operative-v4/manual-gui.json')
    args=parser.parse_args();cfg=TissueConfig();scenario=Scenario()
    if args.case:
        r=json.loads((ROOT/'results/operative-v3'/f'{args.case}.json').read_text(encoding='utf-8'))
        cfg=TissueConfig(**r['config']);scenario=Scenario(**r['scenario'])
    scene=RecoveryUI(cfg,scenario=scenario,authorize_division=args.authorize_division,bridge_clearance_m=.0011)
    try:
        try:r=scene.run(args.auto_authorize)
        except p.error:
            if p.isConnected(scene.client):raise
            r={'success':False,'state':'GUI_CLOSED','stop_reason':'window_closed','operator_key_events':scene.operator_keys}
        args.output.parent.mkdir(exist_ok=True,parents=True)
        args.output.write_text(json.dumps(r,indent=2,allow_nan=False),encoding='utf-8')
    finally:
        if scene.planner is not None and p.isConnected(scene.planner):p.disconnect(scene.planner)
        if p.isConnected(scene.client):p.disconnect(scene.client)

if __name__=='__main__':main()

"""Supported two-arm operator GUI, with safe window-close reporting."""
import argparse
import hashlib
import json
from pathlib import Path
import pybullet as p
from bimanual_exposure import BimanualExposure,Scenario,ROOT

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--auto-authorize',action='store_true')
    parser.add_argument('--yaw',type=float,default=0)
    parser.add_argument('--protected-side',type=int,choices=(-1,1),default=-1)
    parser.add_argument('--output',type=Path,default=ROOT/'results/bimanual/manual-gui.json')
    args = parser.parse_args()
    scene = BimanualExposure(gui=True,scenario=Scenario(yaw_deg=args.yaw,protected_side=args.protected_side))
    try:
        try: report = scene.run(args.auto_authorize)
        except p.error:
            if p.isConnected(scene.client): raise
            report = {'success':False,'state':'GUI_CLOSED','stop_reason':'window_closed',
                      'samples':scene.samples,'work_samples':scene.work_samples}
        report.update(interface_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      interface='interactive_bimanual.py: A authorize, P pause, R resume, S latched stop',
                      keyboard_shortcuts_disabled=True)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
        print(json.dumps({k:report.get(k) for k in ('success','state','stop_reason','work_complete',
             'stop_tip_drift_mm','working_stop_tip_drift_mm','max_stopped_command_delta',
             'working_max_stopped_command_delta')},indent=2),flush=True)
    finally:
        if p.isConnected(scene.client): p.disconnect(scene.client)
    return 0 if report.get('success') or report.get('stop_reason') in ('operator_stop','window_closed') else 1

if __name__ == '__main__': raise SystemExit(main())
